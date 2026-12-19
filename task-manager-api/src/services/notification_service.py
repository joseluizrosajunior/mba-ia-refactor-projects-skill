import logging
import smtplib

from src.config import settings
from src.utils.helpers import utcnow

logger = logging.getLogger(__name__)


class NotificationService:
    """Notificações por e-mail. Credenciais vêm do ambiente; sem SMTP
    configurado, o envio é apenas registrado em log."""

    def __init__(self):
        self.notifications = []

    def send_email(self, to, subject, body):
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            logger.info("SMTP não configurado; e-mail para %s não enviado: %s", to, subject)
            return False
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(
                    settings.SMTP_USER, to, f"Subject: {subject}\n\n{body}"
                )
            logger.info("Email enviado para %s", to)
            return True
        except Exception:
            logger.exception("Erro ao enviar email para %s", to)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (
            f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
            f"Prioridade: {task.priority}\nStatus: {task.status}"
        )
        self.send_email(user.email, subject, body)
        self.notifications.append(
            {
                "type": "task_assigned",
                "user_id": user.id,
                "task_id": task.id,
                "timestamp": utcnow(),
            }
        )

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [n for n in self.notifications if n["user_id"] == user_id]
