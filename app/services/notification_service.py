import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


class NotificationService:
    MAX_ATTEMPTS = 3

    def __init__(self):
        self.notifications = []

    def notifier_acceptation(self, candidature: dict):
        return self._notifier_decision(
            candidature,
            f"Votre candidature {candidature['id']} a ete acceptee."
        )

    def notifier_refus(self, candidature: dict):
        return self._notifier_decision(
            candidature,
            f"Votre candidature {candidature['id']} a ete refusee."
        )

    def _notifier_decision(self, candidature: dict, message: str):
        notification = {
            "etudiant": candidature["etudiant"],
            "message": message,
            "statut_envoi": "En attente",
            "tentatives": 0,
            "erreur": None
        }

        self.notifications.append(notification)

        recipient = candidature.get(
            "email",
            f"etudiant{candidature['id']}@example.com"
        )

        for attempt in range(1, self.MAX_ATTEMPTS + 1):
            notification["tentatives"] = attempt

            try:
                self._send_email(recipient, message)
                notification["statut_envoi"] = "Envoyee"
                notification["erreur"] = None
                break
            except Exception as error:
                notification["erreur"] = str(error)

        if notification["statut_envoi"] != "Envoyee":
            notification["statut_envoi"] = "Echec"

        return notification

    def _send_email(self, recipient: str, message: str):
        host = os.getenv("SMTP_HOST")
        port = int(os.getenv("SMTP_PORT", "587"))
        username = os.getenv("SMTP_USERNAME")
        password = os.getenv("SMTP_PASSWORD")
        sender = os.getenv("SMTP_SENDER", username)

        if not all([host, username, password, sender]):
            raise RuntimeError("Configuration SMTP incomplete")

        email = EmailMessage()
        email["Subject"] = "Decision concernant votre candidature"
        email["From"] = sender
        email["To"] = recipient
        email.set_content(message)

        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=10) as server:
                server.login(username, password)
                server.send_message(email)
        else:
            with smtplib.SMTP(host, port, timeout=10) as server:
                server.starttls()
                server.login(username, password)
                server.send_message(email)
