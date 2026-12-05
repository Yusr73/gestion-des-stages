class NotificationService:
    def __init__(self):
        self.notifications = []

    def notifier_acceptation(self, candidature: dict):
        notification = {
            "etudiant": candidature["etudiant"],
            "message": f"Votre candidature {candidature['id']} a été acceptée."
        }
        self.notifications.append(notification)
        return notification
