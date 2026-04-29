import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    
    WECHAT_APPID = os.environ.get('WECHAT_APPID')
    WECHAT_SECRET = os.environ.get('WECHAT_SECRET')
    
    MAP_API_KEY = os.environ.get('MAP_API_KEY')
    
    TASK_RADIUS = os.environ.get('TASK_RADIUS', 500)  # 任务搜索半径，单位米
    TASK_TIME_LIMIT = os.environ.get('TASK_TIME_LIMIT', 3600)  # 任务时限，单位秒
