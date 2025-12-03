# Create your views here.
import datetime
import uuid

from rest_framework.decorators import api_view, authentication_classes

from myapp import utils
from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import User
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import UserSerializer, LoginLogSerializer
from myapp.utils import md5value, bcrypt_hash, check_password


def make_login_log(request):
    try:
        username = request.data['username']
        data = {
            "username": username,
            "ip": utils.get_ip(request),
            "ua": utils.get_ua(request)
        }
        serializer = LoginLogSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
        else:
            print(serializer.errors)
    except Exception as e:
        print(e)


@api_view(['POST'])
def admin_login(request):
    username = request.data['username']
    password = request.data['password']

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='用户名或密码错误')
    
    # 后台登录允许管理员（role='0'）和演示账号（role='2'），拒绝普通用户（role='1'）
    if user.role == '1':
        return APIResponse(code=1, msg='该帐号不是管理员账号，无法登录后台系统')
    
    # 验证密码（支持MD5和bcrypt，自动升级）
    is_valid, need_upgrade = check_password(password, user.password)
    if not is_valid:
        return APIResponse(code=1, msg='用户名或密码错误')

    # 如果密码是MD5格式，自动升级为bcrypt
    if need_upgrade:
        user.password = bcrypt_hash(password)
        user.save(update_fields=['password'])
    
    # 使用UUID生成随机admin_token（解决token可预测问题）
    new_admin_token = str(uuid.uuid4()).replace('-', '')
    # 设置admin_token过期时间为7天后（解决token永久有效问题）
    expire_time = datetime.datetime.now() + datetime.timedelta(days=7)
    
    data = {
        'username': username,
        'admin_token': new_admin_token,  # 使用UUID生成随机token
        'admin_token_expire_time': expire_time  # 设置过期时间
    }
    serializer = UserSerializer(user, data=data)
    if serializer.is_valid():
        serializer.save()
        make_login_log(request)
        return APIResponse(code=0, msg='登录成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='登录失败')


@api_view(['GET'])
def info(request):
    if request.method == 'GET':
        pk = request.GET.get('id', -1)
        user = User.objects.get(pk=pk)
        serializer = UserSerializer(user)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        keyword = request.GET.get("keyword", '')
        users = User.objects.filter(username__contains=keyword).order_by('-create_time')
        serializer = UserSerializer(users, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def create(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    print(request.data)
    if not request.data.get('username', None) or not request.data.get('password', None):
        return APIResponse(code=1, msg='用户名或密码不能为空')
    users = User.objects.filter(username=request.data['username'])
    if len(users) > 0:
        return APIResponse(code=1, msg='该用户名已存在')

    data = request.data.copy()
    data.update({'password': bcrypt_hash(request.data['password'])})  # 使用bcrypt加密
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def update(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    data = request.data.copy()
    if 'username' in data.keys():
        del data['username']
    if 'password' in data.keys():
        del data['password']
    serializer = UserSerializer(user, data=data)
    print(serializer.is_valid())
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    else:
        print(serializer.errors)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def reset_status(request):
    """
    管理员解除用户逾期/异常状态
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    user.status = '0'
    user.save(update_fields=['status'])
    serializer = UserSerializer(user)
    return APIResponse(code=0, msg='用户状态已恢复正常', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def updatePwd(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    password = request.data.get('password', None)
    newPassword1 = request.data.get('newPassword1', None)
    newPassword2 = request.data.get('newPassword2', None)

    if not password or not newPassword1 or not newPassword2:
        return APIResponse(code=1, msg='不能为空')

    # 验证原密码（支持MD5和bcrypt）
    is_valid, need_upgrade = check_password(password, user.password)
    if not is_valid:
        return APIResponse(code=1, msg='原密码不正确')

    if newPassword1 != newPassword2:
        return APIResponse(code=1, msg='两次密码不一致')

    data = request.data.copy()
    data.update({'password': bcrypt_hash(newPassword1)})  # 新密码使用bcrypt加密
    serializer = UserSerializer(user, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delete(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        ids = request.GET.get('ids')
        ids_arr = ids.split(',')
        User.objects.filter(id__in=ids_arr).delete()
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    return APIResponse(code=0, msg='删除成功')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def admin_logout(request):
    """后台退出登录，清除admin_token（解决退出不清理问题）"""
    try:
        adminToken = request.META.get("HTTP_ADMINTOKEN", "")
        if adminToken:
            users = User.objects.filter(admin_token=adminToken)
            if len(users) > 0:
                user = users[0]
                # 清除admin_token和过期时间
                user.admin_token = None
                user.admin_token_expire_time = None
                user.save()
                return APIResponse(code=0, msg='退出成功')
        return APIResponse(code=1, msg='退出失败')
    except Exception as e:
        return APIResponse(code=1, msg='退出失败: ' + str(e))
