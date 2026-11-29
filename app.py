import os
from functools import wraps
from urllib.parse import urlsplit
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, g, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint
from werkzeug.security import check_password_hash, generate_password_hash
from patterns.user_factory import UserFactory
from patterns.appointment_facade import AppointmentFacade
from patterns.observer import AppointmentSubject, ConsoleNotificationObserver, DatabaseNotificationObserver

db = SQLAlchemy()

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("Please sign in before booking an appointment.", "error")
            return redirect(url_for("login", next=request.url))
        return view(*args, **kwargs)
    return wrapped_view

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    fee = db.Column(db.Float, nullable=False, default=500)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_email = db.Column(db.String(120), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"), nullable=False)
    appointment_date = db.Column(db.String(10), nullable=False)
    appointment_time = db.Column(db.String(5), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    doctor = db.relationship("Doctor", backref="appointments")
    __table_args__ = (
        UniqueConstraint("doctor_id", "appointment_date", "appointment_time",
                         name="uq_doctor_date_time"),
    )

class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointment.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(20), default="Unpaid")
    appointment = db.relationship("Appointment", backref=db.backref("bill", uselist=False))

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipient = db.Column(db.String(120), nullable=False)
    message = db.Column(db.String(250), nullable=False)
    status = db.Column(db.String(20), default="Unread")

def seed_demo_data():
    db.create_all()

    demo_doctors = [
        Doctor(name="Dr. Ayesha Rahman", specialization="Cardiology", fee=800),
        Doctor(name="Dr. Tanvir Hasan", specialization="Dermatology", fee=600),
        Doctor(name="Dr. Nusrat Jahan", specialization="Medicine", fee=500),
        Doctor(name="Dr. Farhan Kabir", specialization="Pediatrics", fee=550),
        Doctor(name="Dr. Samira Ahmed", specialization="Neurology", fee=750),
        Doctor(name="Dr. Rehan Chowdhury", specialization="Orthopedics", fee=700),
    ]
    for doctor in demo_doctors:
        if not Doctor.query.filter_by(name=doctor.name).first():
            db.session.add(doctor)
    db.session.flush()

    if not User.query.filter_by(email="patient@carepoint.demo").first():
        demo_patient = UserFactory.create(
            "patient", "Demo Patient", "patient@carepoint.demo"
        )
        db.session.add(User(
            name=demo_patient.name,
            email=demo_patient.email,
            password_hash=generate_password_hash("demo123"),
            role=demo_patient.role,
        ))

    if Appointment.query.count() == 0:
        ayesha = Doctor.query.filter_by(name="Dr. Ayesha Rahman").first()
        tanvir = Doctor.query.filter_by(name="Dr. Tanvir Hasan").first()
        nusrat = Doctor.query.filter_by(name="Dr. Nusrat Jahan").first()
        farhan = Doctor.query.filter_by(name="Dr. Farhan Kabir").first()

        appointments = [
            Appointment(patient_name="Nadia Islam", patient_email="nadia@example.com",
                        doctor=ayesha, appointment_date="2026-11-24", appointment_time="09:30",
                        status="Confirmed"),
            Appointment(patient_name="Rafiq Uddin", patient_email="rafiq@example.com",
                        doctor=tanvir, appointment_date="2026-11-25", appointment_time="11:00",
                        status="Pending"),
            Appointment(patient_name="Mariam Akter", patient_email="mariam@example.com",
                        doctor=nusrat, appointment_date="2026-11-26", appointment_time="14:30",
                        status="Confirmed"),
            Appointment(patient_name="Arman Hossain", patient_email="arman@example.com",
                        doctor=farhan, appointment_date="2026-11-22", appointment_time="10:30",
                        status="Completed"),
        ]
        db.session.add_all(appointments)
        db.session.flush()

        db.session.add_all([
            Bill(appointment_id=appointments[0].id, amount=ayesha.fee, payment_status="Paid"),
            Bill(appointment_id=appointments[2].id, amount=nusrat.fee, payment_status="Unpaid"),
            Bill(appointment_id=appointments[3].id, amount=farhan.fee, payment_status="Paid"),
        ])
        db.session.add_all([
            Notification(recipient="nadia@example.com",
                         message="Appointment #1: Confirmed", status="Read"),
            Notification(recipient="rafiq@example.com",
                         message="Your appointment request is pending review", status="Unread"),
        ])

    db.session.commit()

def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "assignment-demo-secret-change-me")
    database_url = os.getenv("DATABASE_URL", "sqlite:///clinic_demo.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    # Neon requires SSL; SQLAlchemy/psycopg can use this connection option.
    if database_url.startswith("postgresql://") and "sslmode=" not in database_url:
        database_url += ("&" if "?" in database_url else "?") + "sslmode=require"
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = db.session.get(User, user_id) if user_id is not None else None
        if user_id is not None and g.user is None:
            session.clear()

    @app.context_processor
    def inject_logged_in_user():
        return {"logged_in_user": g.user}

    @app.route("/")
    def index():
        doctors = Doctor.query.order_by(Doctor.name).all()
        appointments = Appointment.query.order_by(Appointment.id.desc()).limit(5).all()
        pending_count = Appointment.query.filter_by(status="Pending").count()
        confirmed_count = Appointment.query.filter_by(status="Confirmed").count()
        completed_count = Appointment.query.filter_by(status="Completed").count()
        paid_total = db.session.query(db.func.coalesce(db.func.sum(Bill.amount), 0)).filter_by(
            payment_status="Paid").scalar()
        unread_count = Notification.query.filter_by(status="Unread").count()
        return render_template(
            "index.html",
            doctors=doctors,
            appointments=appointments,
            pending_count=pending_count,
            confirmed_count=confirmed_count,
            completed_count=completed_count,
            paid_total=paid_total,
            unread_count=unread_count,
        )

    @app.route("/doctors")
    def doctors():
        term = request.args.get("q", "").strip()
        query = Doctor.query
        if term:
            query = query.filter(Doctor.specialization.ilike(f"%{term}%"))
        return render_template("doctors.html", doctors=query.order_by(Doctor.name).all(), term=term)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if g.user is not None:
            return redirect(url_for("book"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not name or not email or not password:
                flash("Please complete every field.", "error")
            elif len(password) < 8:
                flash("Password must be at least 8 characters.", "error")
            elif User.query.filter_by(email=email).first():
                flash("An account with that email already exists.", "error")
            else:
                user = User(
                    name=name,
                    email=email,
                    password_hash=generate_password_hash(password),
                    role="patient",
                )
                db.session.add(user)
                db.session.commit()
                session.clear()
                session["user_id"] = user.id
                flash("Your account has been created.", "success")
                return redirect(url_for("book"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.user is not None:
            return redirect(url_for("book"))

        next_url = request.args.get("next") or request.form.get("next", "")
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(email=email).first()

            if user is None or not check_password_hash(user.password_hash, password):
                flash("Invalid email or password.", "error")
            else:
                session.clear()
                session["user_id"] = user.id
                flash("You are signed in.", "success")
                if next_url.startswith("/") and not next_url.startswith("//") and "\\" not in next_url:
                    parsed_url = urlsplit(next_url)
                    if not parsed_url.netloc and not parsed_url.scheme:
                        return redirect(next_url)
                return redirect(url_for("book"))

        return render_template("login.html", next_url=next_url)

    @app.post("/logout")
    def logout():
        session.clear()
        flash("You are signed out.", "success")
        return redirect(url_for("index"))

    @app.route("/book", methods=["GET", "POST"])
    @login_required
    def book():
        doctors = Doctor.query.order_by(Doctor.name).all()
        if request.method == "POST":
            doctor_id = request.form.get("doctor_id", type=int)
            date = request.form.get("appointment_date", "")
            time = request.form.get("appointment_time", "")
            doctor = db.session.get(Doctor, doctor_id) if doctor_id else None
            if not all([doctor, date, time]):
                flash("Please complete every field.", "error")
                return render_template("book.html", doctors=doctors)
            try:
                facade = AppointmentFacade(db.session, notify)
                appointment = facade.book(
                    g.user.name, g.user.email, doctor, date, time
                )
                db.session.commit()
                flash(f"Appointment #{appointment.id} created (Pending).", "success")
                return redirect(url_for("appointments"))
            except ValueError as exc:
                db.session.rollback()
                flash(str(exc), "error")
        return render_template("book.html", doctors=doctors)

    @app.route("/appointments")
    def appointments():
        rows = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
        return render_template("appointments.html", appointments=rows)

    @app.post("/appointments/<int:appointment_id>/status")
    def update_status(appointment_id):
        appointment = db.session.get(Appointment, appointment_id)
        if not appointment:
            flash("Appointment not found.", "error")
            return redirect(url_for("appointments"))
        status = request.form.get("status")
        if status not in {"Confirmed", "Cancelled", "Completed"}:
            flash("Invalid status.", "error")
        else:
            appointment.status = status
            notify(appointment.patient_email, f"Appointment #{appointment.id}: {status}")
            db.session.commit()
            flash("Appointment status updated.", "success")
        return redirect(url_for("appointments"))

    @app.route("/billing")
    def billing():
        rows = Appointment.query.order_by(Appointment.id.desc()).all()
        return render_template("billing.html", appointments=rows)

    @app.post("/billing/<int:appointment_id>")
    def create_bill(appointment_id):
        appointment = db.session.get(Appointment, appointment_id)
        if not appointment:
            flash("Appointment not found.", "error")
        elif not appointment.bill:
            db.session.add(Bill(appointment_id=appointment.id, amount=appointment.doctor.fee))
            db.session.commit()
            flash("Invoice created.", "success")
        return redirect(url_for("billing"))

    @app.route("/notifications")
    def notifications():
        return render_template("notifications.html",
                               notifications=Notification.query.order_by(Notification.id.desc()).all())

    @app.route("/api/doctors")
    def api_doctors():
        return jsonify([{"id": d.id, "name": d.name, "specialization": d.specialization,
                         "fee": d.fee} for d in Doctor.query.order_by(Doctor.name).all()])

    @app.route("/api/appointments", methods=["GET"])
    def api_appointments():
        return jsonify([{"id": a.id, "patient": a.patient_name, "doctor": a.doctor.name,
                         "date": a.appointment_date, "time": a.appointment_time,
                         "status": a.status} for a in Appointment.query.all()])

    @app.cli.command("init-db")
    def init_db():
        seed_demo_data()
        print("Database initialized with demo doctors, patients, appointments, bills, and notifications.")

    return app

def notify(recipient, message):
    subject = AppointmentSubject()
    subject.attach(ConsoleNotificationObserver())
    subject.attach(DatabaseNotificationObserver(
        recipient,
        lambda: db.session.add(Notification(recipient=recipient, message=message)),
    ))
    subject.notify(message)

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        seed_demo_data()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
