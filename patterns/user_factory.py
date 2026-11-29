class Patient:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.role = "patient"

class DoctorUser:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.role = "doctor"

class Admin:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.role = "admin"

class UserFactory:
    """Creational pattern: creates role-specific user objects."""

    @staticmethod
    def create(role, name, email):
        classes = {"patient": Patient, "doctor": DoctorUser, "admin": Admin}
        if role not in classes:
            raise ValueError("Unknown user role")
        return classes[role](name, email)
