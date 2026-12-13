"""REST API blueprint (JSON endpoints under /api)."""
from flask import Blueprint

bp = Blueprint('api', __name__)

# Importing the view modules registers their routes on bp.
from app.api import users, errors, tokens  # noqa: E402,F401
