class NotificationService:
    def __init__(self):
        self.notifications = []

    def notifier_acceptation(self, candidature: dict):
        notification = {
            "etudiant": candidature["etudiant"],
            "message": (
                f"Votre candidature {candidature['id']} "
                "a ete acceptee."
            )
        }
        self.notifications.append(notification)
        return notification
