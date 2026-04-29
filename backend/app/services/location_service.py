import math
from geopy.distance import geodesic
from app.models import Task
from app import db

class LocationService:
    
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """
        计算两个经纬度之间的距离（米）
        """
        return geodesic((lat1, lon1), (lat2, lon2)).meters
    
    @staticmethod
    def is_within_radius(lat1, lon1, lat2, lon2, radius):
        """
        检查点1是否在点2的指定半径范围内
        """
        distance = LocationService.calculate_distance(lat1, lon1, lat2, lon2)
        return distance <= radius
    
    @staticmethod
    def get_nearby_tasks(latitude, longitude, radius=500):
        """
        获取指定范围内的任务
        """
        all_tasks = Task.query.filter_by(is_active=True).all()
        
        nearby_tasks = []
        for task in all_tasks:
            distance = LocationService.calculate_distance(
                latitude, longitude,
                task.latitude, task.longitude
            )
            if distance <= radius:
                task.distance = distance
                nearby_tasks.append(task)
        
        nearby_tasks.sort(key=lambda x: x.distance)
        return nearby_tasks
    
    @staticmethod
    def get_bounding_box(latitude, longitude, radius):
        """
        计算指定半径的边界框
        返回: (min_lat, max_lat, min_lon, max_lon)
        """
        lat_rad = math.radians(latitude)
        lon_rad = math.radians(longitude)
        
        earth_radius = 6371000  # 地球半径，米
        
        delta_lat = radius / earth_radius
        delta_lon = math.asin(math.sin(delta_lat) / math.cos(lat_rad))
        
        min_lat = math.degrees(lat_rad - delta_lat)
        max_lat = math.degrees(lat_rad + delta_lat)
        min_lon = math.degrees(lon_rad - delta_lon)
        max_lon = math.degrees(lon_rad + delta_lon)
        
        return (min_lat, max_lat, min_lon, max_lon)
    
    @staticmethod
    def get_address_by_location(latitude, longitude, api_key=None):
        """
        根据经纬度获取地址（使用地图API）
        """
        import requests
        
        if not api_key:
            from flask import current_app
            api_key = current_app.config.get('MAP_API_KEY')
        
        if not api_key:
            return None
        
        url = f"https://apis.map.qq.com/ws/geocoder/v1/?location={latitude},{longitude}&key={api_key}"
        
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data.get('status') == 0:
                return data.get('result', {}).get('address')
        except Exception as e:
            print(f"获取地址失败: {e}")
        
        return None
