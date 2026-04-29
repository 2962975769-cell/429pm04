from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import Badge, UserBadge, UserTask

@api_bp.route('/badges', methods=['GET'])
@jwt_required()
def get_badges():
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = Badge.query.order_by(Badge.rarity.desc(), Badge.id)
    pagination = query.paginate(page=page, per_page=per_page)
    
    badges = []
    for badge in pagination.items:
        is_unlocked = UserBadge.query.filter_by(
            user_id=user_id,
            badge_id=badge.id
        ).first() is not None
        
        progress = 0
        if badge.condition_type == 'tasks_completed':
            completed_tasks = UserTask.query.filter_by(
                user_id=user_id,
                status='completed'
            ).count()
            progress = min(completed_tasks, badge.condition_value)
        
        badge_dict = badge.to_dict()
        badge_dict['is_unlocked'] = is_unlocked
        badge_dict['progress'] = progress
        badge_dict['progress_percentage'] = int((progress / badge.condition_value * 100)) if badge.condition_value > 0 else 0
        
        badges.append(badge_dict)
    
    return jsonify({
        'badges': badges,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@api_bp.route('/badges/my', methods=['GET'])
@jwt_required()
def get_my_badges():
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = UserBadge.query.filter_by(user_id=user_id).order_by(UserBadge.unlocked_at.desc())
    pagination = query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'badges': [ub.to_dict() for ub in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@api_bp.route('/badges/<int:badge_id>', methods=['GET'])
@jwt_required()
def get_badge_detail(badge_id):
    user_id = get_jwt_identity()
    
    badge = Badge.query.get(badge_id)
    
    if not badge:
        return jsonify({'error': '徽章不存在'}), 404
    
    is_unlocked = UserBadge.query.filter_by(
        user_id=user_id,
        badge_id=badge.id
    ).first() is not None
    
    progress = 0
    if badge.condition_type == 'tasks_completed':
        completed_tasks = UserTask.query.filter_by(
            user_id=user_id,
            status='completed'
        ).count()
        progress = min(completed_tasks, badge.condition_value)
    
    badge_dict = badge.to_dict()
    badge_dict['is_unlocked'] = is_unlocked
    badge_dict['progress'] = progress
    badge_dict['progress_percentage'] = int((progress / badge.condition_value * 100)) if badge.condition_value > 0 else 0
    
    return jsonify(badge_dict), 200
