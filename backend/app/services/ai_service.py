import json
from datetime import datetime

class AIService:
    
    def analyze_task_submission(self, submission):
        """
        AI分析用户投稿的任务
        返回分析结果和推荐状态
        """
        title = submission.title or ''
        description = submission.description or ''
        task_type = submission.task_type or ''
        
        analysis_results = self._mock_ai_analysis(title, description, task_type)
        
        return {
            'analysis': json.dumps(analysis_results, ensure_ascii=False),
            'recommendation': analysis_results.get('recommendation', 'pending'),
            'score': analysis_results.get('score', 0.5)
        }
    
    def _mock_ai_analysis(self, title, description, task_type):
        """
        模拟AI分析（实际项目中应调用真实AI API）
        """
        score = 0.5
        issues = []
        suggestions = []
        
        if not title or len(title.strip()) < 5:
            issues.append("标题太短或不完整")
            score -= 0.2
        elif len(title) > 50:
            issues.append("标题过长")
            score -= 0.1
        
        if not description or len(description.strip()) < 20:
            issues.append("任务描述不够详细")
            score -= 0.15
            suggestions.append("建议添加更多任务详情，例如具体做什么、注意事项等")
        
        valid_task_types = ['exploration', 'photo', 'quiz', 'interaction']
        if task_type not in valid_task_types:
            issues.append(f"任务类型无效，有效类型: {', '.join(valid_task_types)}")
            score -= 0.2
        
        sensitive_keywords = ['违法', '违规', '危险', '赌博', '色情', '暴力']
        full_text = title + ' ' + description
        for keyword in sensitive_keywords:
            if keyword in full_text:
                issues.append(f"内容包含敏感关键词: {keyword}")
                score -= 0.3
        
        title_keywords = ['探索', '发现', '寻找', '参观', '打卡', '拍照', '了解', '学习']
        for keyword in title_keywords:
            if keyword in title:
                score += 0.1
                break
        
        recommendation = 'pending'
        if score >= 0.7:
            recommendation = 'approved'
        elif score < 0.3:
            recommendation = 'rejected'
        
        return {
            'score': max(0, min(1, score)),
            'issues': issues,
            'suggestions': suggestions,
            'recommendation': recommendation,
            'analysis_time': datetime.utcnow().isoformat()
        }
    
    def validate_task_location(self, latitude, longitude):
        """
        验证任务位置是否有效
        """
        valid_lat = -90 <= latitude <= 90
        valid_lon = -180 <= longitude <= 180
        
        return {
            'is_valid': valid_lat and valid_lon,
            'latitude_valid': valid_lat,
            'longitude_valid': valid_lon
        }
    
    def generate_task_suggestions(self, location_info):
        """
        根据位置信息生成任务建议
        """
        suggestions = []
        
        location_type = location_info.get('type', 'general')
        
        if location_type == 'historic':
            suggestions.append({
                'title': f"探索{location_info.get('name', '历史古迹')}",
                'description': f"前往{location_info.get('name', '历史古迹')}，了解其历史背景和文化意义。",
                'task_type': 'exploration',
                'points': 150
            })
            suggestions.append({
                'title': f"拍摄{location_info.get('name', '古迹')}的独特视角",
                'description': f"在{location_info.get('name', '古迹')}寻找一个独特的拍摄角度，展现其建筑美学。",
                'task_type': 'photo',
                'points': 100
            })
        
        elif location_type == 'park':
            suggestions.append({
                'title': f"{location_info.get('name', '公园')}自然探索",
                'description': f"在{location_info.get('name', '公园')}中寻找3种不同的植物，观察并记录它们的特征。",
                'task_type': 'exploration',
                'points': 120
            })
        
        else:
            suggestions.append({
                'title': f"发现{location_info.get('name', '周边')}的隐藏特色",
                'description': "探索周边区域，寻找一个鲜为人知但有趣的地点，记录你的发现。",
                'task_type': 'exploration',
                'points': 100
            })
            suggestions.append({
                'title': "与当地人互动",
                'description': "与一位当地居民交谈，了解他们对这个区域的印象和推荐。",
                'task_type': 'interaction',
                'points': 80
            })
        
        return suggestions
