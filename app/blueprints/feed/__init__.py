from flask import Blueprint

bp = Blueprint('feed', __name__)

from app.blueprints.feed import routes
