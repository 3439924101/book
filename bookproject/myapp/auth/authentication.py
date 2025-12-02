from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication
from django.utils import timezone

from myapp.models import User


# 后台接口认证
class AdminTokenAuthtication(BaseAuthentication):
    def authenticate(self, request):
        adminToken = request.META.get("HTTP_ADMINTOKEN")
        print("检查adminToken==>" + adminToken)
        users = User.objects.filter(admin_token=adminToken)
        """
        判定条件：
            1. 传了adminToken 
            2. 查到了该帐号 
            3. 该帐号必须是管理员（role='0'）或演示账号（role='2'），拒绝普通用户（role='1'）
            4. admin_token未过期（新增）
        """
        if not adminToken or users.count == 0 or users[0].role == '1':
            raise exceptions.AuthenticationFailed("AUTH_FAIL_END")
        
        # 检查admin_token是否过期
        user = users[0]
        if user.admin_token_expire_time:
            # 使用timezone.now()获取当前时间（考虑时区）
            if timezone.now() > user.admin_token_expire_time:
                raise exceptions.AuthenticationFailed("AUTH_FAIL_END")
        
        print('adminToken验证通过')
        return (user, None)


# 前台接口认证
class TokenAuthtication(BaseAuthentication):
    def authenticate(self, request):
        token = request.META.get("HTTP_TOKEN", "")
        if token is not None:
            print("检查token==>" + token)
            users = User.objects.filter(token=token)
            # print(users)
            """
            判定条件：
                1. 传了token 
                2. 查到了该帐号 
                3. 该帐号必须是普通用户（role='1'），拒绝管理员（role='0'）和演示账号（role='2'）
                4. token未过期（新增）
            """
            if not token or users.count == 0 or users[0].role != '1':
                raise exceptions.AuthenticationFailed("AUTH_FAIL_FRONT")
            
            # 检查token是否过期
            user = users[0]
            if user.token_expire_time:
                # 使用timezone.now()获取当前时间（考虑时区）
                if timezone.now() > user.token_expire_time:
                    raise exceptions.AuthenticationFailed("AUTH_FAIL_FRONT")
            
            print('token验证通过')
            return (user, None)
        else:
            print("检查token==>token 为空")
            raise exceptions.AuthenticationFailed("AUTH_FAIL_FRONT")
