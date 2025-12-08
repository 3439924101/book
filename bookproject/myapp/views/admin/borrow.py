# Create your views here.
import datetime

from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Borrow, Book
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import BorrowSerializer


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
        borrows = Borrow.objects.all().order_by('-borrow_time')
        serializer = BorrowSerializer(borrows, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def create(request):
    """
    创建借书
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    data = request.data.copy()
    book = Book.objects.get(pk=data['book'])
    if book.repertory <= 0:
        return APIResponse(code=1, msg='库存不足')

    # 检查是否已有正在借阅中(status='1')或待确认借书(status='0')的记录
    borrows = Borrow.objects.filter(book=data['book']).filter(user=data['user']).filter(status__in=['0', '1'])
    if len(borrows) > 0:
        return APIResponse(code=1, msg='该用户已经借过该书了或已有待确认的借书申请')

    create_time = datetime.datetime.now()
    data['create_time'] = create_time
    data['expect_time'] = create_time + datetime.timedelta(days=60)
    serializer = BorrowSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        # 减库存
        book.repertory = book.repertory - 1
        book.save()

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
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = BorrowSerializer(borrow, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def return_book(request):
    """
    还书
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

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
        book = Book.objects.get(pk=request.data['book'])
        book.repertory = book.repertory + 1
        book.save()

        # 如无其它逾期记录，自动解除逾期状态
        _clear_user_overdue_status(borrow.user)

        return APIResponse(code=0, msg='借书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delay(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    if borrow.delayed:
        return APIResponse(code=1, msg='已超最大延期次数')
    else:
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


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def confirm_borrow(request):
    """
    管理员确认借书（将status从'0'改为'1'）
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    # 只能确认待确认借书的记录
    if borrow.status != '0':
        return APIResponse(code=1, msg='只能确认待确认借书的记录')

    # 将状态改为已确认借书（正在借阅中）
    data = {
        'status': '1'
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='确认借书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='确认失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def confirm_return(request):
    """
    管理员确认还书（将status从'3'改为'2'，并加库存）
    """
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    # 只能确认待确认还书的记录
    if borrow.status != '3':
        return APIResponse(code=1, msg='只能确认待确认还书的记录')

    # 加库存
    book = borrow.book
    book.repertory = book.repertory + 1
    book.save()

    # 将状态改为已还书，并记录还书时间
    from django.utils import timezone
    data = {
        'status': '2',
        'return_time': timezone.now()
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        
        # 如无其它逾期记录，自动解除逾期状态
        _clear_user_overdue_status(borrow.user)

        return APIResponse(code=0, msg='确认还书成功', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='确认失败')


@api_view(['POST'])
@authentication_classes([AdminTokenAuthtication])
def delete(request):
    if isDemoAdminUser(request):
        return APIResponse(code=1, msg='演示帐号无法操作')

    try:
        ids = request.GET.get('ids')
        ids_arr = ids.split(',')
        Borrow.objects.filter(id__in=ids_arr).delete()
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    return APIResponse(code=0, msg='删除成功')
