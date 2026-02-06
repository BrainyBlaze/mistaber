"""Email notification service using SendGrid."""

import asyncio
import html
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


def _send_email_sync(to_email: str, subject: str, html_content: str) -> None:
    """Send an email via SendGrid (synchronous). Called in a thread executor."""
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


def send_email(to_email: str, subject: str, html_content: str) -> None:
    """Fire-and-forget email: runs SendGrid in a background thread to avoid blocking the event loop."""
    try:
        loop = asyncio.get_running_loop()
        loop.run_in_executor(None, _send_email_sync, to_email, subject, html_content)
    except RuntimeError:
        # No running event loop (e.g. tests) — send synchronously
        _send_email_sync(to_email, subject, html_content)


def send_welcome_email(username: str, email: str) -> None:
    """Send welcome email to newly registered user."""
    safe_user = html.escape(username)
    send_email(
        to_email=email,
        subject="Welcome to Mistaber",
        html_content=f"""
        <h2>Welcome to Mistaber, {safe_user}!</h2>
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
    safe_user = html.escape(username)
    safe_email = html.escape(email)
    send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] New user registration: {safe_user}",
        html_content=f"""
        <h3>New User Registration</h3>
        <ul>
            <li><strong>Username:</strong> {safe_user}</li>
            <li><strong>Email:</strong> {safe_email}</li>
        </ul>
        <p>To activate this user, run:</p>
        <pre>UPDATE users SET status = 'active' WHERE username = '{safe_user}';</pre>
        """,
    )


def send_admin_new_session(username: str, session_name: str) -> None:
    """Notify admin that a user created a new encoding session."""
    config = _get_config()
    if not config or not config["admin_email"]:
        return
    safe_user = html.escape(username)
    safe_session = html.escape(session_name)
    send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] New session: {safe_session}",
        html_content=f"""
        <h3>New Encoding Session</h3>
        <ul>
            <li><strong>User:</strong> {safe_user}</li>
            <li><strong>Session:</strong> {safe_session}</li>
        </ul>
        """,
    )


def send_admin_session_finalized(username: str, session_name: str, phase: str) -> None:
    """Notify admin that a user finalized an encoding session."""
    config = _get_config()
    if not config or not config["admin_email"]:
        return
    safe_user = html.escape(username)
    safe_session = html.escape(session_name)
    safe_phase = html.escape(phase)
    send_email(
        to_email=config["admin_email"],
        subject=f"[Mistaber] Session finalized: {safe_session}",
        html_content=f"""
        <h3>Session Finalized</h3>
        <ul>
            <li><strong>User:</strong> {safe_user}</li>
            <li><strong>Session:</strong> {safe_session}</li>
            <li><strong>Final phase:</strong> {safe_phase}</li>
        </ul>
        """,
    )
