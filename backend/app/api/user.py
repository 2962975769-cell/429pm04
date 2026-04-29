from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import User, UserTask, UserBadge, UserStoryFragment, UserCoupon

@api_bp.route('/user/stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    total_tasks = UserTask.query.filter_by(user_id=user_id).count()
    completed_tasks = UserTask.query.filter_by(user_id=user_id, status='completed').count()
    total_points = db.session.query(db.func.sum(UserTask.points_earned)).filter_by(
        user_id=user_id,
        status='completed'
    ).scalar() or 0
    
    total_badges = UserBadge.query.filter_by(user_id=user_id).count()
    total_fragments = UserStoryFragment.query.filter_by(user_id=user_id).count()
    total_coupons = UserCoupon.query.filter_by(user_id=user_id).count()
    
    return jsonify({
        'user': user.to_dict(),
        'stats': {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'total_points': total_points,
            'total_badges': total_badges,
            'total_fragments': total_fragments,
            'total_coupons': total_coupons
        }
    }), 200

@api_bp.route('/user/history', methods=['GET'])
@jwt_required()
def get_user_history():
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = UserTask.query.filter_by(
        user_id=user_id,
        status='completed'
    ).order_by(UserTask.completed_at.desc())
    
    pagination = query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'history': [ut.to_dict() for ut in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200
