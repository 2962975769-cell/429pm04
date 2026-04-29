from app.models import Badge, UserBadge, UserTask, UserStoryFragment, Story, StoryFragment
from app import db
from datetime import datetime

class BadgeService:
    
    @staticmethod
    def check_and_award_badges(user_id):
        """
        检查用户是否满足徽章条件并授予
        返回新获得的徽章（如果有）
        """
        stats = BadgeService._get_user_stats(user_id)
        
        badges = Badge.query.all()
        user_badge_ids = [ub.badge_id for ub in UserBadge.query.filter_by(user_id=user_id).all()]
        
        new_badges = []
        
        for badge in badges:
            if badge.id in user_badge_ids:
                continue
            
            if BadgeService._check_condition(badge, stats):
                user_badge = UserBadge(
                    user_id=user_id,
                    badge_id=badge.id,
                    unlocked_at=datetime.utcnow()
                )
                db.session.add(user_badge)
                new_badges.append(badge)
        
        if new_badges:
            db.session.commit()
        
        return new_badges[0] if new_badges else None
    
    @staticmethod
    def _get_user_stats(user_id):
        """
        获取用户统计数据
        """
        completed_tasks = UserTask.query.filter_by(
            user_id=user_id,
            status='completed'
        ).count()
        
        total_points = db.session.query(db.func.sum(UserTask.points_earned)).filter_by(
            user_id=user_id,
            status='completed'
        ).scalar() or 0
        
        completed_stories = 0
        stories = Story.query.all()
        for story in stories:
            total_fragments = story.total_fragments
            unlocked_fragments = UserStoryFragment.query.join(
                UserStoryFragment.story_fragment
            ).filter(
                StoryFragment.story_id == story.id,
                UserStoryFragment.user_id == user_id
            ).count()
            
            if total_fragments > 0 and unlocked_fragments >= total_fragments:
                completed_stories += 1
        
        return {
            'completed_tasks': completed_tasks,
            'total_points': total_points,
            'completed_stories': completed_stories
        }
    
    @staticmethod
    def _check_condition(badge, stats):
        """
        检查是否满足徽章条件
        """
        condition_type = badge.condition_type
        condition_value = badge.condition_value
        
        if condition_type == 'tasks_completed':
            return stats['completed_tasks'] >= condition_value
        elif condition_type == 'points_earned':
            return stats['total_points'] >= condition_value
        elif condition_type == 'story_complete':
            return stats['completed_stories'] >= condition_value
        
        return False
    
    @staticmethod
    def create_badge(name, description, image_url, condition_type, 
                     condition_value, rarity='common'):
        """
        创建新徽章
        """
        badge = Badge(
            name=name,
            description=description,
            image_url=image_url,
            condition_type=condition_type,
            condition_value=condition_value,
            rarity=rarity
        )
        
        db.session.add(badge)
        db.session.commit()
        
        return badge
    
    @staticmethod
    def get_user_badge_progress(user_id, badge_id):
        """
        获取用户某徽章的进度
        """
        badge = Badge.query.get(badge_id)
        if not badge:
            return None
        
        stats = BadgeService._get_user_stats(user_id)
        
        current = 0
        if badge.condition_type == 'tasks_completed':
            current = stats['completed_tasks']
        elif badge.condition_type == 'points_earned':
            current = stats['total_points']
        elif badge.condition_type == 'story_complete':
            current = stats['completed_stories']
        
        return {
            'current': current,
            'target': badge.condition_value,
            'percentage': int(current / badge.condition_value * 100) if badge.condition_value > 0 else 0,
            'is_complete': current >= badge.condition_value
        }
