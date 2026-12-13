"""Production logging handlers for microblog (moved out of create_app)."""
import logging
import os
from logging.handlers import RotatingFileHandler, SMTPHandler

LOG_FORMAT = ('%(asctime)s %(levelname)s: %(message)s '
              '[in %(pathname)s:%(lineno)d]')


def configure_logging(app):
    """Attach the e-mail and stdout/file handlers to ``app.logger``."""
    if app.config['MAIL_SERVER']:
        app.logger.addHandler(_mail_handler(app.config))
    app.logger.addHandler(_stream_or_file_handler(app.config))
    app.logger.setLevel(logging.INFO)
    app.logger.info('Microblog startup')


def _mail_handler(config):
    """Build an SMTP handler that e-mails ERROR records to the admins."""
    has_credentials = config['MAIL_USERNAME'] or config['MAIL_PASSWORD']
    credentials = ((config['MAIL_USERNAME'], config['MAIL_PASSWORD'])
                   if has_credentials else None)
    handler = SMTPHandler(
        mailhost=(config['MAIL_SERVER'], config['MAIL_PORT']),
        fromaddr='no-reply@' + config['MAIL_SERVER'],
        toaddrs=config['ADMINS'], subject='Microblog Failure',
        credentials=credentials,
        secure=() if config['MAIL_USE_TLS'] else None)
    handler.setLevel(logging.ERROR)
    return handler


def _stream_or_file_handler(config):
    """Log to stdout if LOG_TO_STDOUT is set, otherwise to a rotating file."""
    if config['LOG_TO_STDOUT']:
        handler = logging.StreamHandler()
    else:
        os.makedirs('logs', exist_ok=True)
        handler = RotatingFileHandler('logs/microblog.log',
                                      maxBytes=10240, backupCount=10)
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
    handler.setLevel(logging.INFO)
    return handler
