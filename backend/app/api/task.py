from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import Task, UserTask, StoryFragment, UserStoryFragment, Badge, UserBadge
from app.services.location_service import LocationService
from app.services.task_service import TaskService
from datetime import datetime

@api_bp.route('/tasks/nearby', methods=['GET'])
@jwt_required()
def get_nearby_tasks():
    user_id = get_jwt_identity()
    
    latitude = request.args.get('latitude', type=float)
    longitude = request.args.get('longitude', type=float)
    radius = request.args.get('radius', 500, type=int)
    
    if not latitude or not longitude:
        return jsonify({'error': '缺少位置参数'}), 400
    
    location_service = LocationService()
    nearby_tasks = location_service.get_nearby_tasks(latitude, longitude, radius)
    
    return jsonify({
        'tasks': [task.to_dict() for task in nearby_tasks]
    }), 200

@api_bp.route('/tasks/open-box', methods=['POST'])
@jwt_required()
def open_task_box():
    user_id = get_jwt_identity()
    
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    if not latitude or not longitude:
        return jsonify({'error': '缺少位置参数'}), 400
    
    try:
        task_service = TaskService()
        task = task_service.get_random_task(user_id, latitude, longitude)
        
        if not task:
            return jsonify({'error': '附近暂无可用任务'}), 404
        
        user_task = UserTask(
            user_id=user_id,
            task_id=task.id,
            status='active',
            started_at=datetime.utcnow()
        )
        
        db.session.add(user_task)
        db.session.commit()
        
        return jsonify({
            'user_task': user_task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/tasks/<int:user_task_id>', methods=['GET'])
@jwt_required()
def get_task_detail(user_task_id):
    user_id = get_jwt_identity()
    
    user_task = UserTask.query.filter_by(id=user_task_id, user_id=user_id).first()
    
    if not user_task:
        return jsonify({'error': '任务不存在'}), 404
    
    return jsonify(user_task.to_dict()), 200

@api_bp.route('/tasks/<int:user_task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(user_task_id):
    user_id = get_jwt_identity()
    
    data = request.get_json()
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    proof_image = data.get('proof_image')
    proof_text = data.get('proof_text')
    
    if not latitude or not longitude:
        return jsonify({'error': '缺少位置参数'}), 400
    
    user_task = UserTask.query.filter_by(id=user_task_id, user_id=user_id).first()
    
    if not user_task:
        return jsonify({'error': '任务不存在'}), 404
    
    if user_task.status != 'active':
        return jsonify({'error': '任务状态不正确'}), 400
    
    task = user_task.task
    
    location_service = LocationService()
    is_in_range = location_service.is_within_radius(
        latitude, longitude,
        task.latitude, task.longitude,
        task.radius
    )
    
    if not is_in_range:
        return jsonify({'error': '不在任务范围内'}), 400
    
    if datetime.utcnow() > user_task.started_at.replace(second=0, microsecond=0) + datetime.timedelta(seconds=task.time_limit):
        user_task.status = 'failed'
        db.session.commit()
        return jsonify({'error': '任务已超时'}), 400
    
    user_task.status = 'completed'
    user_task.completed_at = datetime.utcnow()
    user_task.proof_image = proof_image
    user_task.proof_text = proof_text
    user_task.points_earned = task.points
    
    rewards = {
        'points': task.points,
        'story_fragment': None,
        'badge': None,
        'coupon': None
    }
    
    if task.story_fragment_id:
        existing_fragment = UserStoryFragment.query.filter_by(
            user_id=user_id,
            story_fragment_id=task.story_fragment_id
        ).first()
        
        if not existing_fragment:
            story_fragment = StoryFragment.query.get(task.story_fragment_id)
            user_story_fragment = UserStoryFragment(
                user_id=user_id,
                story_fragment_id=task.story_fragment_id
            )
            db.session.add(user_story_fragment)
            rewards['story_fragment'] = story_fragment.to_dict()
    
    from app.services.badge_service import BadgeService
    badge_service = BadgeService()
    new_badge = badge_service.check_and_award_badges(user_id)
    if new_badge:
        rewards['badge'] = new_badge.to_dict()
    
    db.session.commit()
    
    return jsonify({
        'message': '任务完成',
        'user_task': user_task.to_dict(),
        'rewards': rewards
    }), 200

@api_bp.route('/tasks/my', methods=['GET'])
@jwt_required()
def get_my_tasks():
    user_id = get_jwt_identity()
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = UserTask.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(UserTask.id.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'tasks': [ut.to_dict() for ut in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200
