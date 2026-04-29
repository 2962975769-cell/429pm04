from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api import api_bp
from app import db
from app.models import Coupon, UserCoupon
from datetime import datetime

@api_bp.route('/coupons', methods=['GET'])
@jwt_required()
def get_available_coupons():
    user_id = get_jwt_identity()
    
    latitude = request.args.get('latitude', type=float)
    longitude = request.args.get('longitude', type=float)
    radius = request.args.get('radius', 3000, type=int)
    
    now = datetime.utcnow()
    query = Coupon.query.filter(
        Coupon.valid_from <= now,
        Coupon.valid_to >= now,
        Coupon.used_quantity < Coupon.total_quantity
    )
    
    if latitude and longitude:
        from app.services.location_service import LocationService
        location_service = LocationService()
        
        all_coupons = query.all()
        nearby_coupons = []
        
        for coupon in all_coupons:
            if coupon.latitude and coupon.longitude:
                distance = location_service.calculate_distance(
                    latitude, longitude,
                    coupon.latitude, coupon.longitude
                )
                if distance <= radius:
                    coupon_dict = coupon.to_dict()
                    coupon_dict['distance'] = int(distance)
                    nearby_coupons.append(coupon_dict)
        
        nearby_coupons.sort(key=lambda x: x['distance'])
        coupons = nearby_coupons
    else:
        coupons = [c.to_dict() for c in query.all()]
    
    return jsonify({
        'coupons': coupons
    }), 200

@api_bp.route('/coupons/my', methods=['GET'])
@jwt_required()
def get_my_coupons():
    user_id = get_jwt_identity()
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = UserCoupon.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(UserCoupon.unlocked_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'coupons': [uc.to_dict() for uc in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@api_bp.route('/coupons/<int:coupon_id>/claim', methods=['POST'])
@jwt_required()
def claim_coupon(coupon_id):
    user_id = get_jwt_identity()
    
    coupon = Coupon.query.get(coupon_id)
    
    if not coupon:
        return jsonify({'error': '优惠券不存在'}), 404
    
    now = datetime.utcnow()
    if now < coupon.valid_from or now > coupon.valid_to:
        return jsonify({'error': '优惠券不在有效期内'}), 400
    
    if coupon.used_quantity >= coupon.total_quantity:
        return jsonify({'error': '优惠券已被领完'}), 400
    
    existing = UserCoupon.query.filter_by(
        user_id=user_id,
        coupon_id=coupon_id
    ).first()
    
    if existing:
        return jsonify({'error': '您已领取过此优惠券'}), 400
    
    user_coupon = UserCoupon(
        user_id=user_id,
        coupon_id=coupon_id,
        status='unused'
    )
    
    db.session.add(user_coupon)
    db.session.commit()
    
    return jsonify({
        'message': '领取成功',
        'user_coupon': user_coupon.to_dict()
    }), 200

@api_bp.route('/coupons/<int:user_coupon_id>/use', methods=['POST'])
@jwt_required()
def use_coupon(user_coupon_id):
    user_id = get_jwt_identity()
    
    user_coupon = UserCoupon.query.filter_by(
        id=user_coupon_id,
        user_id=user_id
    ).first()
    
    if not user_coupon:
        return jsonify({'error': '优惠券不存在'}), 404
    
    if user_coupon.status != 'unused':
        return jsonify({'error': '优惠券状态不正确'}), 400
    
    now = datetime.utcnow()
    if now > user_coupon.coupon.valid_to:
        user_coupon.status = 'expired'
        db.session.commit()
        return jsonify({'error': '优惠券已过期'}), 400
    
    user_coupon.status = 'used'
    user_coupon.used_at = now
    db.session.commit()
    
    return jsonify({
        'message': '使用成功',
        'user_coupon': user_coupon.to_dict()
    }), 200
