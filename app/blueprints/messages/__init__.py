from flask import Blueprint

bp = Blueprint('messages', __name__)

from app.blueprints.messages import routes
