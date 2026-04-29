from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    openid = db.Column(db.String(64), unique=True, index=True)
    nickname = db.Column(db.String(64))
    avatar_url = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    
    tasks = db.relationship('UserTask', backref='user', lazy='dynamic')
    badges = db.relationship('UserBadge', backref='user', lazy='dynamic')
    story_fragments = db.relationship('UserStoryFragment', backref='user', lazy='dynamic')
    submitted_tasks = db.relationship('SubmittedTask', backref='user', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'openid': self.openid,
            'nickname': self.nickname,
            'avatar_url': self.avatar_url,
            'created_at': self.created_at.isoformat()
        }

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    task_type = db.Column(db.String(32))  # exploration, photo, quiz, interaction
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(256))
    radius = db.Column(db.Integer, default=100)  # 任务完成半径，单位米
    time_limit = db.Column(db.Integer, default=3600)  # 任务时限，单位秒
    points = db.Column(db.Integer, default=100)
    story_fragment_id = db.Column(db.Integer, db.ForeignKey('story_fragment.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'task_type': self.task_type,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'radius': self.radius,
            'time_limit': self.time_limit,
            'points': self.points,
            'story_fragment_id': self.story_fragment_id,
            'created_at': self.created_at.isoformat()
        }

class UserTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'))
    status = db.Column(db.String(32), default='pending')  # pending, active, completed, failed
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    proof_image = db.Column(db.String(256))
    proof_text = db.Column(db.Text)
    points_earned = db.Column(db.Integer, default=0)
    
    task = db.relationship('Task', backref='user_tasks')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'task_id': self.task_id,
            'status': self.status,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'proof_image': self.proof_image,
            'proof_text': self.proof_text,
            'points_earned': self.points_earned,
            'task': self.task.to_dict() if self.task else None
        }

class StoryFragment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    story_id = db.Column(db.Integer, db.ForeignKey('story.id'))
    fragment_order = db.Column(db.Integer)  # 在故事中的顺序
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    tasks = db.relationship('Task', backref='story_fragment', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'story_id': self.story_id,
            'fragment_order': self.fragment_order,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'created_at': self.created_at.isoformat()
        }

class Story(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    area = db.Column(db.String(128))  # 故事所在区域
    total_fragments = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    fragments = db.relationship('StoryFragment', backref='story', lazy='dynamic', order_by='StoryFragment.fragment_order')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'area': self.area,
            'total_fragments': self.total_fragments,
            'created_at': self.created_at.isoformat()
        }

class UserStoryFragment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    story_fragment_id = db.Column(db.Integer, db.ForeignKey('story_fragment.id'))
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    story_fragment = db.relationship('StoryFragment', backref='user_fragments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'story_fragment_id': self.story_fragment_id,
            'unlocked_at': self.unlocked_at.isoformat(),
            'story_fragment': self.story_fragment.to_dict() if self.story_fragment else None
        }

class Badge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(256))
    condition_type = db.Column(db.String(32))  # tasks_completed, story_complete, points_earned
    condition_value = db.Column(db.Integer)  # 完成条件值
    rarity = db.Column(db.String(32), default='common')  # common, rare, epic, legendary
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    users = db.relationship('UserBadge', backref='badge', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'image_url': self.image_url,
            'condition_type': self.condition_type,
            'condition_value': self.condition_value,
            'rarity': self.rarity,
            'created_at': self.created_at.isoformat()
        }

class UserBadge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    badge_id = db.Column(db.Integer, db.ForeignKey('badge.id'))
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'badge_id': self.badge_id,
            'unlocked_at': self.unlocked_at.isoformat(),
            'badge': self.badge.to_dict() if self.badge else None
        }

class SubmittedTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    task_type = db.Column(db.String(32))
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(256))
    status = db.Column(db.String(32), default='pending')  # pending, approved, rejected
    review_comment = db.Column(db.Text)
    ai_analysis = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'task_type': self.task_type,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'status': self.status,
            'review_comment': self.review_comment,
            'ai_analysis': self.ai_analysis,
            'created_at': self.created_at.isoformat(),
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None
        }

class Coupon(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    merchant_name = db.Column(db.String(128), nullable=False)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    discount_type = db.Column(db.String(32))  # percentage, fixed, free
    discount_value = db.Column(db.Float)
    min_spend = db.Column(db.Float, default=0)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    address = db.Column(db.String(256))
    valid_from = db.Column(db.DateTime)
    valid_to = db.Column(db.DateTime)
    total_quantity = db.Column(db.Integer, default=0)
    used_quantity = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'merchant_name': self.merchant_name,
            'title': self.title,
            'description': self.description,
            'discount_type': self.discount_type,
            'discount_value': self.discount_value,
            'min_spend': self.min_spend,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'valid_from': self.valid_from.isoformat() if self.valid_from else None,
            'valid_to': self.valid_to.isoformat() if self.valid_to else None,
            'total_quantity': self.total_quantity,
            'used_quantity': self.used_quantity,
            'created_at': self.created_at.isoformat()
        }

class UserCoupon(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    coupon_id = db.Column(db.Integer, db.ForeignKey('coupon.id'))
    status = db.Column(db.String(32), default='unused')  # unused, used, expired
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)
    used_at = db.Column(db.DateTime)
    
    coupon = db.relationship('Coupon', backref='user_coupons')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'coupon_id': self.coupon_id,
            'status': self.status,
            'unlocked_at': self.unlocked_at.isoformat(),
            'used_at': self.used_at.isoformat() if self.used_at else None,
            'coupon': self.coupon.to_dict() if self.coupon else None
        }
