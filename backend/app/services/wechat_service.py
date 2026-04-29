import requests
from flask import current_app

class WeChatService:
    
    def __init__(self, appid=None, secret=None):
        self.appid = appid
        self.secret = secret
        
        if not self.appid:
            self.appid = current_app.config.get('WECHAT_APPID')
        if not self.secret:
            self.secret = current_app.config.get('WECHAT_SECRET')
    
    def get_openid(self, code):
        """
        通过code换取openid和session_key
        """
        url = "https://api.weixin.qq.com/sns/jscode2session"
        params = {
            'appid': self.appid,
            'secret': self.secret,
            'js_code': code,
            'grant_type': 'authorization_code'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'errcode' in data and data['errcode'] != 0:
                raise Exception(f"微信登录失败: {data.get('errmsg', '未知错误')}")
            
            return data.get('openid'), data.get('session_key')
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"请求微信服务器失败: {str(e)}")
    
    def get_access_token(self):
        """
        获取微信接口调用凭证
        """
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            'grant_type': 'client_credential',
            'appid': self.appid,
            'secret': self.secret
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'errcode' in data and data['errcode'] != 0:
                raise Exception(f"获取access_token失败: {data.get('errmsg', '未知错误')}")
            
            return data.get('access_token'), data.get('expires_in')
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"请求微信服务器失败: {str(e)}")
    
    def send_template_message(self, openid, template_id, data, page=None):
        """
        发送模板消息
        """
        access_token, _ = self.get_access_token()
        
        url = f"https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={access_token}"
        
        message_data = {
            'touser': openid,
            'template_id': template_id,
            'data': data
        }
        
        if page:
            message_data['page'] = page
        
        try:
            response = requests.post(url, json=message_data, timeout=10)
            result = response.json()
            
            if result.get('errcode') != 0:
                raise Exception(f"发送模板消息失败: {result.get('errmsg', '未知错误')}")
            
            return True
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"请求微信服务器失败: {str(e)}")
    
    def get_user_info(self, access_token, openid):
        """
        获取用户信息（需要用户授权）
        """
        url = "https://api.weixin.qq.com/sns/userinfo"
        params = {
            'access_token': access_token,
            'openid': openid,
            'lang': 'zh_CN'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'errcode' in data and data['errcode'] != 0:
                raise Exception(f"获取用户信息失败: {data.get('errmsg', '未知错误')}")
            
            return {
                'nickname': data.get('nickname'),
                'avatar_url': data.get('headimgurl'),
                'gender': data.get('sex'),
                'province': data.get('province'),
                'city': data.get('city'),
                'country': data.get('country')
            }
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"请求微信服务器失败: {str(e)}")
