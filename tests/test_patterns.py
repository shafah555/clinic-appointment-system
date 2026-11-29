from unittest.mock import Mock
import pytest

from patterns.appointment_facade import AppointmentFacade
from patterns.observer import AppointmentSubject
from patterns.user_factory import UserFactory


def test_factory_method_creates_patient():
    patient = UserFactory.create("patient", "Demo", "demo@example.com")
    assert patient.role == "patient"
    assert patient.email == "demo@example.com"


@pytest.mark.parametrize(
    ("role", "expected_class"),
    [
        ("doctor", "DoctorUser"),
        ("admin", "Admin"),
    ],
)
def test_factory_method_creates_other_roles(role, expected_class):
    user = UserFactory.create(role, "Demo", "demo@example.com")
    assert user.role == role
    assert user.__class__.__name__ == expected_class


def test_factory_method_rejects_unknown_role():
    with pytest.raises(ValueError, match="Unknown user role"):
        UserFactory.create("unknown", "Demo", "demo@example.com")


def test_facade_uses_mocked_database_and_notification_dependencies():
    session = Mock()
    session.query.return_value.filter_by.return_value.first.return_value = None
    notifier = Mock()
    doctor = Mock(id=17)

    appointment = AppointmentFacade(session, notifier).book(
        "Demo Patient", "demo@example.com", doctor, "2026-12-10", "10:30"
    )

    assert appointment.patient_name == "Demo Patient"
    assert appointment.status == "Pending"
    session.add.assert_called_once_with(appointment)
    notifier.assert_called_once_with(
        "demo@example.com", "Your appointment request was received."
    )


def test_observer_notifies_all_attached_observers():
    received = []

    class Recorder:
        def update(self, message):
            received.append(message)

    subject = AppointmentSubject()
    subject.attach(Recorder())
    subject.notify("Appointment confirmed")

    assert received == ["Appointment confirmed"]
