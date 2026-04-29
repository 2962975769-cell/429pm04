from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import User
from app.services.wechat_service import WeChatService
from datetime import datetime

@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    code = data.get('code')
    
    if not code:
        return jsonify({'error': '缺少code参数'}), 400
    
    try:
        wechat_service = WeChatService()
        openid, session_key = wechat_service.get_openid(code)
        
        user = User.query.filter_by(openid=openid).first()
        
        if not user:
            user = User(openid=openid)
            db.session.add(user)
            db.session.commit()
        
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200

@api_bp.route('/auth/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if 'nickname' in data:
        user.nickname = data['nickname']
    if 'avatar_url' in data:
        user.avatar_url = data['avatar_url']
    
    db.session.commit()
    
    return jsonify(user.to_dict()), 200
