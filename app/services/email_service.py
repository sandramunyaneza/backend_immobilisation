"""Envoi d'e-mails optionnel (SMTP configuré via variables d'environnement)."""
import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)


def _smtp_configured() -> bool:
    return bool(os.getenv("SMTP_HOST") and os.getenv("SMTP_FROM"))


def send_email(to_email: str, subject: str, body_text: str) -> bool:
    """
    Envoie un e-mail si SMTP est configuré.
    Ne journalise jamais le contenu sensible (mot de passe).
    """
    if not _smtp_configured():
        logger.info(
            "SMTP non configuré — e-mail non envoyé à %s (sujet: %s)",
            to_email,
            subject,
        )
        return False

    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    from_addr = os.getenv("SMTP_FROM")
    use_tls = os.getenv("SMTP_TLS", "true").lower() in ("1", "true", "yes")

    msg = MIMEMultipart()
    msg["From"] = from_addr
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body_text, "plain", "utf-8"))

    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            if use_tls:
                server.starttls()
            if user and password:
                server.login(user, password)
            server.sendmail(from_addr, [to_email], msg.as_string())
        return True
    except Exception:
        logger.exception("Échec envoi e-mail à %s", to_email)
        return False


def send_temporary_password_email(to_email: str, temporary_password: str) -> bool:
    """Envoie un mot de passe temporaire (jamais l'ancien mot de passe)."""
    body = (
        "Bonjour,\n\n"
        "Suite à votre demande de réinitialisation, un mot de passe temporaire "
        "a été généré pour votre compte ImmoManager.\n\n"
        f"Mot de passe temporaire : {temporary_password}\n\n"
        "Connectez-vous puis modifiez votre mot de passe dès que possible.\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, contactez votre administrateur.\n"
    )
    return send_email(
        to_email,
        "ImmoManager — Mot de passe temporaire",
        body,
    )


def send_reset_link_email(to_email: str, reset_url: str) -> bool:
    body = (
        "Bonjour,\n\n"
        "Pour réinitialiser votre mot de passe ImmoManager, utilisez le lien suivant "
        f"(valable 24 h) :\n\n{reset_url}\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, ignorez ce message.\n"
    )
    return send_email(
        to_email,
        "ImmoManager — Réinitialisation du mot de passe",
        body,
    )
