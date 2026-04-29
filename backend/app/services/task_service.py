import random
from datetime import datetime, timedelta
from app.models import Task, UserTask
from app.services.location_service import LocationService
from app import db

class TaskService:
    
    @staticmethod
    def get_random_task(user_id, latitude, longitude, radius=500):
        """
        为用户获取一个随机任务
        策略：
        1. 优先获取用户未完成过的任务
        2. 在指定范围内随机选择
        3. 考虑任务的稀有度和故事碎片关联
        """
        from app.models import UserTask
        
        completed_task_ids = db.session.query(UserTask.task_id).filter_by(
            user_id=user_id,
            status='completed'
        ).all()
        completed_task_ids = [t[0] for t in completed_task_ids]
        
        nearby_tasks = LocationService.get_nearby_tasks(latitude, longitude, radius)
        
        uncompleted_tasks = [task for task in nearby_tasks if task.id not in completed_task_ids]
        
        active_task = UserTask.query.filter_by(
            user_id=user_id,
            status='active'
        ).first()
        
        if active_task:
            return None
        
        if uncompleted_tasks:
            weighted_tasks = []
            for task in uncompleted_tasks:
                weight = 1
                if task.story_fragment_id:
                    weight *= 2
                if task.points > 100:
                    weight *= 1.5
                
                weighted_tasks.extend([task] * int(weight * 10))
            
            if weighted_tasks:
                return random.choice(weighted_tasks)
        
        if nearby_tasks:
            return random.choice(nearby_tasks)
        
        all_tasks = Task.query.filter_by(is_active=True).all()
        if all_tasks:
            return random.choice(all_tasks)
        
        return None
    
    @staticmethod
    def create_task(title, description, task_type, latitude, longitude, 
                    address=None, radius=100, time_limit=3600, points=100,
                    story_fragment_id=None):
        """
        创建新任务
        """
        task = Task(
            title=title,
            description=description,
            task_type=task_type,
            latitude=latitude,
            longitude=longitude,
            address=address,
            radius=radius,
            time_limit=time_limit,
            points=points,
            story_fragment_id=story_fragment_id,
            is_active=True
        )
        
        db.session.add(task)
        db.session.commit()
        
        return task
    
    @staticmethod
    def check_task_timeout(user_task):
        """
        检查任务是否超时
        """
        if user_task.status != 'active':
            return False
        
        task = user_task.task
        if not task:
            return False
        
        timeout_time = user_task.started_at + timedelta(seconds=task.time_limit)
        is_timeout = datetime.utcnow() > timeout_time
        
        if is_timeout:
            user_task.status = 'failed'
            db.session.commit()
        
        return is_timeout
    
    @staticmethod
    def get_task_statistics(user_id):
        """
        获取用户任务统计信息
        """
        total = UserTask.query.filter_by(user_id=user_id).count()
        completed = UserTask.query.filter_by(user_id=user_id, status='completed').count()
        failed = UserTask.query.filter_by(user_id=user_id, status='failed').count()
        active = UserTask.query.filter_by(user_id=user_id, status='active').count()
        
        total_points = db.session.query(db.func.sum(UserTask.points_earned)).filter_by(
            user_id=user_id,
            status='completed'
        ).scalar() or 0
        
        return {
            'total': total,
            'completed': completed,
            'failed': failed,
            'active': active,
            'total_points': total_points,
            'completion_rate': int(completed / total * 100) if total > 0 else 0
        }
