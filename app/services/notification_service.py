class NotificationService:
    def __init__(self):
        self.notifications = []

    def notifier_acceptation(self, candidature: dict):
        return self._enregistrer(
            candidature,
            f"Votre candidature {candidature['id']} a ete acceptee."
        )

    def notifier_refus(self, candidature: dict):
        return self._enregistrer(
            candidature,
            f"Votre candidature {candidature['id']} a ete refusee."
        )

    def _enregistrer(self, candidature: dict, message: str):
        notification = {
            "etudiant": candidature["etudiant"],
            "message": message
        }
        self.notifications.append(notification)
        return notification
