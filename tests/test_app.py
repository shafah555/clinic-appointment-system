from app import Doctor, Appointment, User, db
from patterns.observer import DatabaseNotificationObserver
from werkzeug.security import check_password_hash, generate_password_hash

def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"CarePoint" in response.data

def test_doctor_api(client):
    response = client.get("/api/doctors")
    assert response.status_code == 200
    assert response.json[0]["specialization"] == "Cardiology"

def test_appointment_booking_and_duplicate_rejection(client, app):
    client.post("/register", data={
        "name": "Demo Patient",
        "email": "demo@example.com",
        "password": "securepass123",
    })
    data = {
        "doctor_id": "1", "appointment_date": "2026-12-10",
        "appointment_time": "10:00",
        "patient_name": "Spoofed Name",
        "patient_email": "spoofed@example.com",
    }
    first = client.post("/book", data=data, follow_redirects=True)
    assert b"created" in first.data
    second = client.post("/book", data=data, follow_redirects=True)
    assert b"already has an appointment" in second.data
    with app.app_context():
        appointment = Appointment.query.first()
        assert appointment.patient_name == "Demo Patient"
        assert appointment.patient_email == "demo@example.com"

def test_booking_redirects_unauthenticated_visitors_to_login(client):
    response = client.get("/book")
    assert response.status_code == 302
    assert "/login?next=" in response.headers["Location"]

def test_register_login_and_logout(client, app):
    response = client.post("/register", data={
        "name": "New Patient",
        "email": "PATIENT@example.com",
        "password": "securepass123",
    })
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/book")

    with app.app_context():
        user = User.query.filter_by(email="patient@example.com").one()
        assert check_password_hash(user.password_hash, "securepass123")

    client.post("/logout")
    response = client.post("/login", data={
        "email": "patient@example.com",
        "password": "securepass123",
    })
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/book")

    response = client.post("/logout")
    assert response.status_code == 302
    assert client.get("/book").status_code == 302

def test_login_rejects_incorrect_password(client, app):
    with app.app_context():
        db.session.add(User(
            name="Patient",
            email="patient@example.com",
            password_hash=generate_password_hash("correct-password"),
            role="patient",
        ))
        db.session.commit()

    response = client.post("/login", data={
        "email": "patient@example.com",
        "password": "wrong-password",
    }, follow_redirects=True)
    assert b"Invalid email or password" in response.data
    assert client.get("/book").status_code == 302

def test_register_rejects_short_password(client, app):
    response = client.post("/register", data={
        "name": "Patient",
        "email": "patient@example.com",
        "password": "short",
    }, follow_redirects=True)
    assert b"at least 8 characters" in response.data
    with app.app_context():
        assert User.query.count() == 0

def test_database_notification_observer():
    persisted = []
    observer = DatabaseNotificationObserver(
        "demo@example.com",
        lambda: persisted.append(("demo@example.com", "Appointment confirmed")),
    )
    observer.update("Appointment confirmed")
    assert persisted == [("demo@example.com", "Appointment confirmed")]
