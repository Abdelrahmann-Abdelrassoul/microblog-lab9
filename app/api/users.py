"""API endpoints for reading, creating and updating users."""
import sqlalchemy as sa
from flask import request, url_for, abort
from app import db
from app.models import User
from app.api import bp
from app.api.auth import token_auth
from app.api.errors import bad_request

REQUIRED_FIELDS = {'username', 'email', 'password'}


@bp.route('/users/<int:id>', methods=['GET'])
@token_auth.login_required
def get_user(id):
    return db.get_or_404(User, id).to_dict()


@bp.route('/users', methods=['GET'])
@token_auth.login_required
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(sa.select(User), page, per_page,
                                   'api.get_users')


@bp.route('/users/<int:id>/followers', methods=['GET'])
@token_auth.login_required
def get_followers(id):
    user = db.get_or_404(User, id)
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(user.followers.select(), page, per_page,
                                   'api.get_followers', id=id)


@bp.route('/users/<int:id>/following', methods=['GET'])
@token_auth.login_required
def get_following(id):
    user = db.get_or_404(User, id)
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return User.to_collection_dict(user.following.select(), page, per_page,
                                   'api.get_following', id=id)


@bp.route('/users', methods=['POST'])
def create_user():
    """Register a new user from a JSON payload."""
    data = request.get_json()
    if not REQUIRED_FIELDS.issubset(data):
        return bad_request('must include username, email and password fields')
    if _value_taken('username', data['username']):
        return bad_request('please use a different username')
    if _value_taken('email', data['email']):
        return bad_request('please use a different email address')
    user = User()
    user.from_dict(data, new_user=True)
    db.session.add(user)
    db.session.commit()
    return user.to_dict(), 201, {'Location': url_for('api.get_user',
                                                     id=user.id)}


@bp.route('/users/<int:id>', methods=['PUT'])
@token_auth.login_required
def update_user(id):
    """Update the authenticated user's own profile."""
    if token_auth.current_user().id != id:
        abort(403)
    user = db.get_or_404(User, id)
    data = request.get_json()
    if _changes_to_taken_value(data, 'username', user.username):
        return bad_request('please use a different username')
    if _changes_to_taken_value(data, 'email', user.email):
        return bad_request('please use a different email address')
    user.from_dict(data, new_user=False)
    db.session.commit()
    return user.to_dict()


def _value_taken(field, value):
    """Return True if some user already has ``value`` in column ``field``."""
    column = getattr(User, field)
    return db.session.scalar(sa.select(User).where(column == value)) \
        is not None


def _changes_to_taken_value(data, field, current_value):
    """True if ``data`` changes ``field`` to a value another user owns."""
    new_value = data.get(field, current_value)
    return new_value != current_value and _value_taken(field, new_value)
