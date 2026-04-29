from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import SubmittedTask, Task
from datetime import datetime

@api_bp.route('/submissions', methods=['POST'])
@jwt_required()
def submit_task():
    user_id = get_jwt_identity()
    
    data = request.get_json()
    
    required_fields = ['title', 'description', 'task_type', 'latitude', 'longitude']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'缺少必要字段: {field}'}), 400
    
    submission = SubmittedTask(
        user_id=user_id,
        title=data.get('title'),
        description=data.get('description'),
        task_type=data.get('task_type'),
        latitude=data.get('latitude'),
        longitude=data.get('longitude'),
        address=data.get('address', ''),
        status='pending'
    )
    
    from app.services.ai_service import AIService
    ai_service = AIService()
    ai_analysis = ai_service.analyze_task_submission(submission)
    submission.ai_analysis = ai_analysis['analysis']
    submission.status = ai_analysis['recommendation']
    
    db.session.add(submission)
    db.session.commit()
    
    return jsonify({
        'message': '投稿成功，已进行AI审核',
        'submission': submission.to_dict()
    }), 201

@api_bp.route('/submissions', methods=['GET'])
@jwt_required()
def get_my_submissions():
    user_id = get_jwt_identity()
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = SubmittedTask.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(SubmittedTask.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'submissions': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@api_bp.route('/submissions/<int:submission_id>', methods=['GET'])
@jwt_required()
def get_submission_detail(submission_id):
    user_id = get_jwt_identity()
    
    submission = SubmittedTask.query.filter_by(
        id=submission_id,
        user_id=user_id
    ).first()
    
    if not submission:
        return jsonify({'error': '投稿不存在'}), 404
    
    return jsonify(submission.to_dict()), 200

@api_bp.route('/submissions/<int:submission_id>/approve', methods=['POST'])
@jwt_required()
def approve_submission(submission_id):
    user_id = get_jwt_identity()
    
    submission = SubmittedTask.query.filter_by(
        id=submission_id,
        status='pending'
    ).first()
    
    if not submission:
        return jsonify({'error': '投稿不存在或状态不正确'}), 404
    
    task = Task(
        title=submission.title,
        description=submission.description,
        task_type=submission.task_type,
        latitude=submission.latitude,
        longitude=submission.longitude,
        address=submission.address,
        is_active=True
    )
    
    submission.status = 'approved'
    submission.reviewed_at = datetime.utcnow()
    submission.review_comment = '已通过审核并加入公共任务池'
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'message': '审核通过，任务已加入公共任务池',
        'submission': submission.to_dict(),
        'task': task.to_dict()
    }), 200

@api_bp.route('/submissions/<int:submission_id>/reject', methods=['POST'])
@jwt_required()
def reject_submission(submission_id):
    user_id = get_jwt_identity()
    
    data = request.get_json()
    review_comment = data.get('review_comment', '任务不符合要求')
    
    submission = SubmittedTask.query.filter_by(
        id=submission_id,
        status='pending'
    ).first()
    
    if not submission:
        return jsonify({'error': '投稿不存在或状态不正确'}), 404
    
    submission.status = 'rejected'
    submission.reviewed_at = datetime.utcnow()
    submission.review_comment = review_comment
    
    db.session.commit()
    
    return jsonify({
        'message': '审核拒绝',
        'submission': submission.to_dict()
    }), 200
