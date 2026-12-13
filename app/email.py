"""Helpers that send e-mail asynchronously through Flask-Mail."""
from threading import Thread
from flask import current_app
from flask_mail import Message
from app import mail


def send_async_email(app, msg):
    """Send ``msg`` inside an application context (runs in a thread)."""
    with app.app_context():
        mail.send(msg)


# Suppressed python:S107 (7 parameters; our profile allows 6). Justified:
# each parameter maps 1:1 to a Flask-Mail Message field, callers pass all but
# the subject by keyword, and a wrapper object would only add indirection.
# Low risk (maintainability only); revisit if a further parameter is needed.
def send_email(subject, sender, recipients,  # NOSONAR(S107)
               text_body, html_body, attachments=None, sync=False):
    """Build a Flask-Mail message and send it, in a thread unless ``sync``."""
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    if attachments:
        for attachment in attachments:
            msg.attach(*attachment)
    if sync:
        mail.send(msg)
    else:
        Thread(target=send_async_email,
               args=(current_app._get_current_object(), msg)).start()
