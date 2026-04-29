from app import create_app, db
from app.models import User, Task, Story, StoryFragment, Badge, Coupon

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Task': Task,
        'Story': Story,
        'StoryFragment': StoryFragment,
        'Badge': Badge,
        'Coupon': Coupon
    }

@app.cli.command()
def init_db():
    """初始化数据库"""
    db.create_all()
    print('数据库初始化完成！')

@app.cli.command()
def seed_data():
    """填充示例数据"""
    from app.services.task_service import TaskService
    from app.services.badge_service import BadgeService
    
    if Badge.query.count() == 0:
        BadgeService.create_badge(
            name='初出茅庐',
            description='完成第一个任务',
            image_url='/assets/badges/beginner.png',
            condition_type='tasks_completed',
            condition_value=1,
            rarity='common'
        )
        
        BadgeService.create_badge(
            name='小有名气',
            description='完成10个任务',
            image_url='/assets/badges/rising-star.png',
            condition_type='tasks_completed',
            condition_value=10,
            rarity='rare'
        )
        
        BadgeService.create_badge(
            name='城市探险家',
            description='完成50个任务',
            image_url='/assets/badges/explorer.png',
            condition_type='tasks_completed',
            condition_value=50,
            rarity='epic'
        )
        
        BadgeService.create_badge(
            name='传奇探索者',
            description='完成100个任务',
            image_url='/assets/badges/legendary.png',
            condition_type='tasks_completed',
            condition_value=100,
            rarity='legendary'
        )
        
        print('徽章数据填充完成！')
    
    if Story.query.count() == 0:
        story1 = Story(
            title='南锣鼓巷的百年记忆',
            description='探索北京最古老的胡同之一，了解这里的历史变迁',
            area='南锣鼓巷',
            total_fragments=3
        )
        db.session.add(story1)
        db.session.flush()
        
        fragment1 = StoryFragment(
            title='胡同的起源',
            content='南锣鼓巷始建于元代，距今已有700多年的历史。这条胡同呈南北走向，长约800米，东西各有8条对称的胡同，从高空俯视犹如一条蜈蚣，因此也被称为"蜈蚣街"。',
            story_id=story1.id,
            fragment_order=1,
            latitude=39.9392,
            longitude=116.4075
        )
        db.session.add(fragment1)
        
        fragment2 = StoryFragment(
            title='名人故居',
            content='南锣鼓巷历史上曾居住过许多名人。清末大学士文煜的住宅"可园"是保存最完整的四合院之一。此外，茅盾、齐白石、徐悲鸿等文化名人也曾在此居住。',
            story_id=story1.id,
            fragment_order=2,
            latitude=39.9388,
            longitude=116.4082
        )
        db.session.add(fragment2)
        
        fragment3 = StoryFragment(
            title='现代变迁',
            content='如今的南锣鼓巷已成为北京著名的文化街区。传统的四合院与现代的咖啡馆、手工艺品店和谐共存。这里不仅是游客的打卡胜地，也是年轻人寻找创意灵感的地方。',
            story_id=story1.id,
            fragment_order=3,
            latitude=39.9395,
            longitude=116.4068
        )
        db.session.add(fragment3)
        
        db.session.commit()
        print('故事数据填充完成！')
    
    if Task.query.count() == 0:
        TaskService.create_task(
            title='探索南锣鼓巷南口',
            description='来到南锣鼓巷南口，观察这条古老胡同的入口建筑风格，了解胡同的历史背景。',
            task_type='exploration',
            latitude=39.9392,
            longitude=116.4075,
            address='北京市东城区南锣鼓巷南口',
            radius=100,
            time_limit=1800,
            points=100,
            story_fragment_id=1
        )
        
        TaskService.create_task(
            title='拍摄胡同独特视角',
            description='在南锣鼓巷寻找一个独特的拍摄角度，展现这条古老胡同的建筑美学和生活气息。',
            task_type='photo',
            latitude=39.9388,
            longitude=116.4082,
            address='北京市东城区南锣鼓巷',
            radius=150,
            time_limit=2400,
            points=120,
            story_fragment_id=2
        )
        
        TaskService.create_task(
            title='探访特色小店',
            description='在南锣鼓巷选择一家特色小店，了解店主的故事和店铺的特色，记录你的发现。',
            task_type='interaction',
            latitude=39.9395,
            longitude=116.4068,
            address='北京市东城区南锣鼓巷',
            radius=200,
            time_limit=3600,
            points=150,
            story_fragment_id=3
        )
        
        TaskService.create_task(
            title='胡同知识问答',
            description='回答关于北京胡同历史文化的问题，测试你对这座城市的了解程度。',
            task_type='quiz',
            latitude=39.9400,
            longitude=116.4070,
            address='北京市东城区南锣鼓巷区域',
            radius=500,
            time_limit=600,
            points=80
        )
        
        print('任务数据填充完成！')
    
    print('示例数据填充完成！')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
