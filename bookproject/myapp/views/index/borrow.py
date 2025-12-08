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

        # 处理多个状态值的查询（如'0,1'）
        if borrowStatus and ',' in borrowStatus:
            status_list = borrowStatus.split(',')
            borrows = Borrow.objects.all().filter(user=userId).filter(status__in=status_list).order_by('-borrow_time')
        elif borrowStatus:
            borrows = Borrow.objects.all().filter(user=userId).filter(status__contains=borrowStatus).order_by('-borrow_time')
        else:
            borrows = Borrow.objects.all().filter(user=userId).order_by('-borrow_time')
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

    # 检查图书是否已下架
    if book.status == '1':
        error_msg = f'尝试借阅已下架的图书：图书ID={book.id}，书名={book.title}，用户ID={user.id}，用户名={user.username}'
        utils.log_error(request, error_msg)
        return APIResponse(code=1, msg='该图书已下架，无法借阅')

    if book.repertory <= 0:
        return APIResponse(code=1, msg='库存不足')

    # 检查是否已有正在借阅中(status='1')或待确认借书(status='0')的记录
    borrows = Borrow.objects.filter(book=data['book']).filter(user=data['user']).filter(status__in=['0', '1'])
    if len(borrows) > 0:
        return APIResponse(code=1, msg='您已经借过该书了或已有待确认的借书申请')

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

    # 先减库存和扣除积分，然后创建待确认借书记录
    # 减库存
    book.repertory = book.repertory - 1
    book.save()
    
    # 扣除用户积分
    if borrow_points > 0:
        user.score = user.score - borrow_points
        user.save(update_fields=['score'])

    # 创建待确认借书记录（status='0'）
    data['status'] = '0'  # 待确认借书
    data['delayed'] = False
    data['create_time'] = create_time
    data['expect_time'] = create_time + datetime.timedelta(days=60)
    serializer = BorrowSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='借书申请已提交，等待管理员确认', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='借书失败')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def return_book(request):
    """
    还书（申请还书，等待管理员确认）
    """
    try:
        pk = request.GET.get('id', -1)
        borrow = Borrow.objects.get(pk=pk)
    except Borrow.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    # 只能申请还正在借阅中的图书
    if borrow.status != '1':
        return APIResponse(code=1, msg='只能申请还正在借阅中的图书')

    # 创建待确认还书记录（status='3'），不立即加库存
    data = {
        'status': '3'  # 待确认还书
    }
    serializer = BorrowSerializer(borrow, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='还书申请已提交，等待管理员确认', data=serializer.data)
    else:
        print(serializer.errors)
        return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def batch_create(request):
    """
    批量借阅接口（从心愿单批量付费）
    """
    data = request.data.copy()
    book_ids = data.get('bookIds', [])
    
    if not book_ids or not isinstance(book_ids, list):
        return APIResponse(code=1, msg='参数错误：缺少图书ID列表')
    
    if len(book_ids) == 0:
        return APIResponse(code=1, msg='请选择要借阅的图书')
    
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    # 检查用户状态
    if _mark_user_overdue_if_needed(user):
        return APIResponse(code=1, msg='账号存在逾期未归还记录，已被限制借书，请联系管理员处理')
    
    if user.status == '2':
        return APIResponse(code=1, msg='账号处于逾期状态，无法借书，请联系管理员解除')
    if user.status == '1':
        return APIResponse(code=1, msg='账号已被封禁，无法借书')
    
    # 获取所有图书
    books = Book.objects.filter(id__in=book_ids)
    if books.count() != len(book_ids):
        return APIResponse(code=1, msg='部分图书不存在')
    
    # 检查库存和积分
    success_books = []
    failed_books = []
    total_points_needed = 0
    
    for book in books:
        # 检查图书是否已下架
        if book.status == '1':
            error_msg = f'尝试批量借阅已下架的图书：图书ID={book.id}，书名={book.title}，用户ID={user.id}，用户名={user.username}'
            utils.log_error(request, error_msg)
            failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '该图书已下架，无法借阅'})
            continue
        
        # 检查库存
        if book.repertory <= 0:
            failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '库存不足'})
            continue
        
        # 检查是否已借阅（包括待确认的借书申请）
        existing_borrow = Borrow.objects.filter(book=book.id, user=user.id, status__in=['0', '1']).first()
        if existing_borrow:
            failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '您已经借过该书了或已有待确认的借书申请'})
            continue
        
        # 计算所需积分
        try:
            price_value = float(book.price) if book.price else 0
        except (ValueError, TypeError):
            price_value = 0
        borrow_points = int(price_value * 10)
        total_points_needed += borrow_points
        
        success_books.append({
            'book': book,
            'points': borrow_points
        })
    
    # 检查总积分是否足够
    if user.score < total_points_needed:
        return APIResponse(code=1, msg=f'积分不足，需要 {total_points_needed} 积分，当前积分：{user.score}')
    
    # 执行批量借阅
    create_time = datetime.datetime.now()
    success_count = 0
    actual_points_deducted = 0
    
    for item in success_books:
        book = item['book']
        borrow_points = item['points']
        
        try:
            # 再次检查图书状态和库存（防止并发问题）
            book.refresh_from_db()
            if book.status == '1':
                error_msg = f'批量借阅时图书已下架：图书ID={book.id}，书名={book.title}，用户ID={user.id}，用户名={user.username}'
                utils.log_error(request, error_msg)
                failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '该图书已下架，无法借阅'})
                continue
            
            if book.repertory <= 0:
                failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '库存不足'})
                continue
            
            # 再次检查是否已借阅（防止并发问题）
            existing_borrow = Borrow.objects.filter(book=book.id, user=user.id, status__in=['0', '1']).first()
            if existing_borrow:
                failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '您已经借过该书了或已有待确认的借书申请'})
                continue
            
            # 先减库存
            book.repertory = book.repertory - 1
            book.save()
            
            # 创建待确认借阅记录（status='0'）
            borrow_data = {
                'user': user.id,
                'book': book.id,
                'status': '0',  # 待确认借书
                'delayed': False,
                'create_time': create_time,
                'expect_time': create_time + datetime.timedelta(days=60)
            }
            serializer = BorrowSerializer(data=borrow_data)
            if serializer.is_valid():
                serializer.save()
                # 累计扣除的积分
                actual_points_deducted += borrow_points
                # 从心愿单中移除
                if user in book.wish.all():
                    book.wish.remove(user)
                    book.wish_count = max(0, book.wish_count - 1)
                    book.save()
                success_count += 1
            else:
                failed_books.append({'book_id': book.id, 'title': book.title, 'reason': '借阅失败：数据验证失败'})
        except Exception as e:
            failed_books.append({'book_id': book.id, 'title': book.title, 'reason': f'借阅失败：{str(e)}'})
    
    # 统一扣除积分
    if success_count > 0 and actual_points_deducted > 0:
        user.score = user.score - actual_points_deducted
        user.save(update_fields=['score'])
    
    return APIResponse(code=0, msg=f'成功提交 {success_count} 本图书的借阅申请，等待管理员确认', data={
        'success_count': success_count,
        'failed_count': len(failed_books),
        'failed_books': failed_books
    })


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
