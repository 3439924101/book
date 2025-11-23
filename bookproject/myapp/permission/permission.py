from myapp.models import User


def isDemoAdminUser(request):
    """
    检查当前用户是否为演示账号（role='2'）
    演示账号只能进行查询操作，不能进行增删改操作
    """
    adminToken = request.META.get("HTTP_ADMINTOKEN")
    users = User.objects.filter(admin_token=adminToken)
    if len(users) > 0:
        user = users[0]
        if user.role == '2':  # （角色2）表示演示帐号
            print('演示帐号===>')
            return True
    return False
