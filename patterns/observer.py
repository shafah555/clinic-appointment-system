class AppointmentSubject:
    """Behavioral Observer pattern: notifies subscribed observers of a change."""
    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def detach(self, observer):
        self.observers.remove(observer)

    def notify(self, message):
        for observer in self.observers:
            observer.update(message)

class ConsoleNotificationObserver:
    def update(self, message):
        print(f"[DEMO NOTIFICATION] {message}")

class DatabaseNotificationObserver:
    def __init__(self, recipient, persist):
        self.recipient = recipient
        self.persist = persist

    def update(self, message):
        self.persist()
