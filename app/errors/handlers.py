"""404 and 500 handlers returning HTML or JSON as requested."""
from flask import render_template, request
from app import db
from app.errors import bp
from app.api.errors import error_response as api_error_response


def wants_json_response():
    """True if the client prefers a JSON body over an HTML page."""
    accept = request.accept_mimetypes
    return accept.quality('application/json') >= accept.quality('text/html')


@bp.app_errorhandler(404)
def not_found_error(error):
    """Render the 404 page, or a JSON error for API clients."""
    if wants_json_response():
        return api_error_response(404)
    return render_template('errors/404.html'), 404


@bp.app_errorhandler(500)
def internal_error(error):
    """Roll back the failed transaction and render the 500 page."""
    db.session.rollback()
    if wants_json_response():
        return api_error_response(500)
    return render_template('errors/500.html'), 500
