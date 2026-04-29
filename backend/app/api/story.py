from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import Story, StoryFragment, UserStoryFragment

@api_bp.route('/stories', methods=['GET'])
@jwt_required()
def get_stories():
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    area = request.args.get('area')
    
    query = Story.query
    
    if area:
        query = query.filter(Story.area.like(f'%{area}%'))
    
    pagination = query.order_by(Story.created_at.desc()).paginate(page=page, per_page=per_page)
    
    stories = []
    for story in pagination.items:
        total_fragments = story.total_fragments
        unlocked_fragments = UserStoryFragment.query.join(
            StoryFragment, UserStoryFragment.story_fragment_id == StoryFragment.id
        ).filter(
            StoryFragment.story_id == story.id,
            UserStoryFragment.user_id == user_id
        ).count()
        
        story_dict = story.to_dict()
        story_dict['unlocked_fragments'] = unlocked_fragments
        story_dict['progress_percentage'] = int((unlocked_fragments / total_fragments * 100)) if total_fragments > 0 else 0
        stories.append(story_dict)
    
    return jsonify({
        'stories': stories,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@api_bp.route('/stories/<int:story_id>', methods=['GET'])
@jwt_required()
def get_story_detail(story_id):
    user_id = get_jwt_identity()
    
    story = Story.query.get(story_id)
    
    if not story:
        return jsonify({'error': '故事不存在'}), 404
    
    fragments = []
    for fragment in story.fragments:
        is_unlocked = UserStoryFragment.query.filter_by(
            user_id=user_id,
            story_fragment_id=fragment.id
        ).first() is not None
        
        fragment_dict = fragment.to_dict()
        fragment_dict['is_unlocked'] = is_unlocked
        
        if not is_unlocked:
            fragment_dict['content'] = '完成相关任务解锁此故事碎片'
        
        fragments.append(fragment_dict)
    
    story_dict = story.to_dict()
    story_dict['fragments'] = fragments
    
    return jsonify(story_dict), 200

@api_bp.route('/stories/fragments/my', methods=['GET'])
@jwt_required()
def get_my_fragments():
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = UserStoryFragment.query.filter_by(user_id=user_id).order_by(UserStoryFragment.unlocked_at.desc())
    pagination = query.paginate(page=page, per_page=per_page)
    
    return jsonify({
        'fragments': [uf.to_dict() for uf in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200
