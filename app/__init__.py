"""Microblog application package: shared extensions and the app factory."""
import rq
from elasticsearch import Elasticsearch
from flask import Flask, current_app, request
from flask_babel import Babel, lazy_gettext as _l
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from flask_moment import Moment
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from redis import Redis

from app.logging_config import configure_logging
from config import Config


def get_locale():
    """Return the best supported language for the current request."""
    return request.accept_languages.best_match(current_app.config['LANGUAGES'])


db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
login.login_view = 'auth.login'
login.login_message = _l('Please log in to access this page.')
mail = Mail()
moment = Moment()
babel = Babel()
csrf = CSRFProtect()


def create_app(config_class=Config):
    """Create and configure a microblog application instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    csrf.init_app(app)

    _init_extensions(app)
    _init_services(app)
    _register_blueprints(app)

    if not app.debug and not app.testing:
        configure_logging(app)
    return app


def _init_extensions(app):
    """Bind the shared Flask extension objects to ``app``."""
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    mail.init_app(app)
    moment.init_app(app)
    babel.init_app(app, locale_selector=get_locale)


def _init_services(app):
    """Attach the Elasticsearch, Redis and RQ clients to ``app``."""
    search_url = app.config['ELASTICSEARCH_URL']
    app.elasticsearch = Elasticsearch([search_url]) if search_url else None
    app.redis = Redis.from_url(app.config['REDIS_URL'])
    app.task_queue = rq.Queue('microblog-tasks', connection=app.redis)


def _register_blueprints(app):
    """Register all blueprints; the token-authenticated API skips CSRF."""
    from app.errors import bp as errors_bp
    from app.auth import bp as auth_bp
    from app.main import bp as main_bp
    from app.cli import bp as cli_bp
    from app.api import bp as api_bp

    app.register_blueprint(errors_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(cli_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    csrf.exempt(api_bp)


from app import models  # noqa: E402,F401  registers the ORM models
