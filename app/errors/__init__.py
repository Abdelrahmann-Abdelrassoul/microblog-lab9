"""Blueprint with the application-wide error handlers."""
from flask import Blueprint

bp = Blueprint('errors', __name__)

from app.errors import handlers  # noqa: E402,F401  registers the views on bp
