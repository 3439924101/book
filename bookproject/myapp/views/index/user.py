# Create your views here.
import datetime
import uuid

from rest_framework.decorators import api_view, authentication_classes

from myapp import utils
from myapp.auth.authentication import TokenAuthtication
from myapp.handler import APIResponse
from myapp.models import User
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
def login(request):
    username = request.data['username']
    password = request.data['password']

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='用户名或密码错误')

    # 前台登录只允许普通用户（role='1'），拒绝管理员（role='0'）和演示账号（role='2'）
    if user.role == '0':
        return APIResponse(code=1, msg='该帐号为后台管理员帐号，请使用后台登录入口')
    if user.role == '2':
        return APIResponse(code=1, msg='演示账号只能登录后台系统，请使用后台登录入口')

    # 验证密码（支持MD5和bcrypt，自动升级）
    is_valid, need_upgrade = check_password(password, user.password)
    if not is_valid:
        return APIResponse(code=1, msg='用户名或密码错误')

    # 如果密码是MD5格式，自动升级为bcrypt
    if need_upgrade:
        user.password = bcrypt_hash(password)
        user.save(update_fields=['password'])

    # 使用UUID生成随机token（解决token可预测问题）
    new_token = str(uuid.uuid4()).replace('-', '')
    # 设置token过期时间为7天后（解决token永久有效问题）
    expire_time = datetime.datetime.now() + datetime.timedelta(days=7)

    data = {
        'username': username,
        'token': new_token,  # 使用UUID生成随机token
        'token_expire_time': expire_time  # 设置过期时间
    }
    serializer = UserSerializer(user, data=data)
    if serializer.is_valid():
        serializer.save()
        make_login_log(request)
        return APIResponse(code=0, msg='登录成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='登录失败')


@api_view(['POST'])
def register(request):
    print(request.data)
    username = request.data.get('username', None)
    password = request.data.get('password', None)
    repassword = request.data.get('repassword', None)
    if not username or not password or not repassword:
        return APIResponse(code=1, msg='用户名或密码不能为空')
    if password != repassword:
        return APIResponse(code=1, msg='密码不一致')
    users = User.objects.filter(username=username)
    if len(users) > 0:
        return APIResponse(code=1, msg='该用户名已存在')

    data = {
        'username': username,
        'password': bcrypt_hash(password),  # 使用bcrypt加密
        'role': '1',  # 普通用户
        'status': '0',
    }
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        try:
            serializer.save()
            return APIResponse(code=0, msg='创建成功', data=serializer.data)
        except Exception as e:
            print(f'注册失败异常: {str(e)}')
            utils.log_error(request, f'注册失败: {str(e)}')
            return APIResponse(code=1, msg=f'创建失败: {str(e)}')
    else:
        print('序列化器验证失败:', serializer.errors)
        error_msg = '创建失败'
        if serializer.errors:
            # 获取第一个错误信息
            first_error = list(serializer.errors.values())[0]
            if isinstance(first_error, list) and len(first_error) > 0:
                error_msg = first_error[0]
        return APIResponse(code=1, msg=error_msg)


@api_view(['GET'])
def info(request):
    if request.method == 'GET':
        pk = request.GET.get('id', -1)
        user = User.objects.get(pk=pk)
        serializer = UserSerializer(user)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def update(request):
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
    if 'role' in data.keys():
        del data['role']
    # 处理is_private字段：FormData可能传递字符串'true'/'false'，需要转换为布尔值
    if 'is_private' in data.keys():
        is_private_value = data['is_private']
        if isinstance(is_private_value, str):
            data['is_private'] = is_private_value.lower() == 'true'
        elif isinstance(is_private_value, bool):
            data['is_private'] = is_private_value
    serializer = UserSerializer(user, data=data)
    print(serializer.is_valid())
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def updatePwd(request):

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
@authentication_classes([TokenAuthtication])
def logout(request):
    """退出登录，清除token（解决退出不清理问题）"""
    try:
        token = request.META.get("HTTP_TOKEN", "")
        if token:
            users = User.objects.filter(token=token)
            if len(users) > 0:
                user = users[0]
                # 清除token和过期时间
                user.token = None
                user.token_expire_time = None
                user.save()
                return APIResponse(code=0, msg='退出成功')
        return APIResponse(code=1, msg='退出失败')
    except Exception as e:
        return APIResponse(code=1, msg='退出失败: ' + str(e))


@api_view(['GET'])
def getUserProfile(request):
    """
    获取用户公开信息（包括借阅、收藏、心愿单）
    用于展示其他用户的个人页面
    如果用户开启了隐私设置，其他用户无法看到借阅、收藏、心愿单
    """
    if request.method == 'GET':
        user_id = request.GET.get('id', -1)
        
        if user_id in [-1, '-1']:
            return APIResponse(code=1, msg='用户ID不能为空')
        
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return APIResponse(code=1, msg='用户不存在')
        
        # 检查当前登录用户（通过token）
        current_user = None
        token = request.META.get("HTTP_TOKEN", "")
        if token:
            try:
                current_user = User.objects.get(token=token)
            except User.DoesNotExist:
                pass
        
        # 判断是否是本人查看
        is_self = current_user and current_user.id == user.id
        
        # 序列化用户基本信息
        from myapp.serializers import UserPublicProfileSerializer, BorrowSerializer, ListBookSerializer
        user_serializer = UserPublicProfileSerializer(user)
        user_data = user_serializer.data
        
        # 如果用户开启了隐私设置且不是本人，则隐藏借阅、收藏、心愿单数据
        if user.is_private and not is_self:
            # 返回空数据，前端会显示"该用户是私密用户"
            result = {
                'user': user_data,
                'borrowing_books': [],  # 在借
                'returned_books': [],  # 已还
                'collected_books': [],  # 收藏
                'wish_books': [],  # 心愿单
                'is_private': True  # 标记为私密用户
            }
        else:
            # 获取借阅记录（在借和已还）
            from myapp.models import Borrow
            borrowing_books = Borrow.objects.filter(user=user, status='1').select_related('book').order_by('-borrow_time')
            returned_books = Borrow.objects.filter(user=user, status='2').select_related('book').order_by('-return_time')
            
            borrowing_serializer = BorrowSerializer(borrowing_books, many=True)
            returned_serializer = BorrowSerializer(returned_books, many=True)
            
            # 获取收藏的图书
            collected_books = user.collect_books.all()[:100]  # 限制最多100本
            collected_serializer = ListBookSerializer(collected_books, many=True)
            
            # 获取心愿单图书
            wish_books = user.wish_books.all()[:100]  # 限制最多100本
            wish_serializer = ListBookSerializer(wish_books, many=True)
            
            # 组装返回数据
            result = {
                'user': user_data,
                'borrowing_books': borrowing_serializer.data,  # 在借
                'returned_books': returned_serializer.data,  # 已还
                'collected_books': collected_serializer.data,  # 收藏
                'wish_books': wish_serializer.data,  # 心愿单
                'is_private': False  # 不是私密用户或本人查看
            }
        
        return APIResponse(code=0, msg='查询成功', data=result)