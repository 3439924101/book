# Create your views here.
import datetime

from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import TokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Borrow, Book, User
from myapp.serializers import BorrowSerializer
from myapp import utils


def _mark_user_overdue_if_needed(user):
    """
    检查用户是否存在逾期未归还的记录，如存在则将用户状态标记为逾期
    """
    has_overdue = Borrow.objects.filter(
        user=user,
        status='1',
        expect_time__lt=timezone.now()
    ).exists()
    if has_overdue and user.status != '2':
        user.status = '2'
        user.save(update_fields=['status'])
    return has_overdue


def _clear_user_overdue_status(user):
    """
    如果用户不存在其他逾期记录，则自动恢复用户状态
    """
    still_overdue = Borrow.objects.filter(
        user=user,
        status='1',
        expect_time__lt=timezone.now()
    ).exists()
    if not still_overdue and user.status == '2':
        user.status = '0'
        user.save(update_fields=['status'])


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        userId = request.GET.get('userId', -1)
        borrowStatus = request.GET.get('borrowStatus', '')

        if userId not in [-1, '-1']:
            try:
                user = User.objects.get(pk=userId)
                _mark_user_overdue_if_needed(user)
            except User.DoesNotExist:
                pass

        borrows = Borrow.objects.all().filter(user=userId).filter(status__contains=borrowStatus).order_by('-borrow_time')
        serializer = BorrowSerializer(borrows, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def create(request):
    """
    创建借书
    """

    data = request.data.copy()
    if data['user'] is None or data['book'] is None:
        return APIResponse(code=1, msg='参数错误')

    try:
        user = User.objects.get(pk=data['user'])
    except User.DoesNotExist:
        return APIResponse(code=1, msg='用户不存在')

    # 如果存在逾期记录，自动标记账户
    if _mark_user_overdue_if_needed(user):
        return APIResponse(code=1, msg='账号存在逾期未归还记录，已被限制借书，请联系管理员处理')

    if user.status == '2':
        return APIResponse(code=1, msg='账号处于逾期状态，无法借书，请联系管理员解除')
    if user.status == '1':
        return APIResponse(code=1, msg='账号已被封禁，无法借书')

    try:
        book = Book.objects.get(pk=data['book'])
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    if book.repertory <= 0:
        return APIResponse(code=1, msg='库存不足')

    borrows = Borrow.objects.filter(book=data['book']).filter(user=data['user']).filter(status='1')
    if len(borrows) > 0:
        return APIResponse(code=1, msg='您已经借过该书了')

    # 检查用户积分是否足够
    # price字段存储的是价格（元），1元=10积分
    try:
        price_value = float(book.price) if book.price else 0
    except (ValueError, TypeError):
        price_value = 0
    borrow_points = int(price_value * 10)  # 价格转积分：1元=10积分
    if user.score < borrow_points:
        return APIResponse(code=1, msg=f'积分不足，借阅该图书需要 {borrow_points} 积分（价格：{price_value}元），当前积分：{user.score}')

    create_time = datetime.datetime.now()

    data['status'] = '1'
    data['delayed'] = False
    data['create_time'] = create_time
    data['expect_time'] = create_time + datetime.timedelta(days=60)
    serializer = BorrowSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        # 减库存
        book.repertory = book.repertory - 1
        book.save()
        
        # 扣除用户积分
        if borrow_points > 0:
            user.score = user.score - borrow_points
            user.save(update_fields=['score'])

        return APIResponse(code=0, msg='借书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='借书失败')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def return_book(request):
    """
    还书
    """
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    data = {
        'status': 2
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        # 加库存
        bookId = request.data['book']
        book = Book.objects.get(pk=bookId)
        book.repertory = book.repertory + 1
        book.save()

        # 如无其它逾期记录，自动解除逾期状态
        _clear_user_overdue_status(borrow.user)

        return APIResponse(code=0, msg='还书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def delay(request):
    """
    延期功能
    要求：
    - 只能延期"在借"状态的图书
    - 不能延期"已还"状态的图书
    - 不能延期"逾期"的图书
    - 单次借阅中，一本图书只能延期一次
    - 延期30天
    """
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    # 检查图书是否已还
    if borrow.status == '2':
        return APIResponse(code=1, msg='已还的图书无法延期')

    # 检查图书是否逾期
    if borrow.status == '1' and borrow.expect_time and borrow.expect_time < timezone.now():
        return APIResponse(code=1, msg='逾期的图书无法延期')

    # 检查是否已经延期过
    if borrow.delayed:
        return APIResponse(code=1, msg='该图书已延期，无法再次延期')

    # 执行延期操作
    data = {
        "delayed": True,
        "expect_time": borrow.expect_time + datetime.timedelta(days=30)
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='延期成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='延期失败')
