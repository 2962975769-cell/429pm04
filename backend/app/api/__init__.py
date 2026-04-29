from flask import Blueprint

api_bp = Blueprint('api', __name__)

from app.api import auth, task, story, badge, user, coupon, submission
