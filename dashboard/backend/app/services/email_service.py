"""Email notification service using SendGrid."""
import logging
import os

logger = logging.getLogger(__name__)


def _get_config():
    """Get SendGrid configuration. Returns None if not configured."""
    api_key = os.environ.get("SENDGRID_API_KEY")
    sender = os.environ.get("SENDGRID_SENDER")
    admin_email = os.environ.get("ADMIN_EMAIL")
    if not api_key or not sender:
        return None
    return {"api_key": api_key, "sender": sender, "admin_email": admin_email}


def _send_email(to_email: str, subject: str, html_content: str) -> None:
    """Send an email via SendGrid. Fire-and-forget: logs errors, never raises."""
    config = _get_config()
    if not config:
        logger.debug("SendGrid not configured, skipping email to %s", to_email)
        return
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail

        message = Mail(
            from_email=config["sender"],
            to_emails=to_email,
            subject=subject,
            html_content=html_content,
        )
        sg = SendGridAPIClient(config["api_key"])
        sg.send(message)
        logger.info("Email sent to %s: %s", to_email, subject)
    except Exception as e:
        logger.error("Failed to send email to %s: %s", to_email, e)


def send_welcome_email(username: str, email: str) -> None:
    """Send welcome email to newly registered user."""
    _send_email(
        to_email=email,
        subject="Welcome to Mistaber",
        html_content=f"""
        <h2>Welcome to Mistaber, {username}!</h2>
        <p>Thank you for registering. An administrator will review your account
        and contact you once it has been activated.</p>
        <p>— The Mistaber Team</p>
        """,
    )


def send_admin_new_user(username: str, email: str) -> None:
    """Notify admin about a new user registration."""
    config = _get_config()
    if not config or not config["admin_email"]:
        return
    _send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] New user registration: {username}",
        html_content=f"""
        <h3>New User Registration</h3>
        <ul>
            <li><strong>Username:</strong> {username}</li>
            <li><strong>Email:</strong> {email}</li>
        </ul>
        <p>To activate this user, run:</p>
        <pre>UPDATE users SET status = 'active' WHERE username = '{username}';</pre>
        """,
    )


def send_admin_new_session(username: str, session_name: str) -> None:
    """Notify admin that a user created a new encoding session."""
    config = _get_config()
    if not config or not config["admin_email"]:
        return
    _send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] New session: {session_name}",
        html_content=f"""
        <h3>New Encoding Session</h3>
        <ul>
            <li><strong>User:</strong> {username}</li>
            <li><strong>Session:</strong> {session_name}</li>
        </ul>
        """,
    )


def send_admin_session_finalized(username: str, session_name: str, phase: str) -> None:
    """Notify admin that a user finalized an encoding session."""
    config = _get_config()
    if not config or not config["admin_email"]:
        return
    _send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] Session finalized: {session_name}",
        html_content=f"""
        <h3>Session Finalized</h3>
        <ul>
            <li><strong>User:</strong> {username}</li>
            <li><strong>Session:</strong> {session_name}</li>
            <li><strong>Final phase:</strong> {phase}</li>
        </ul>
        """,
    )
