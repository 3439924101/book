# Create your views here.
from django.db import connection
from django.db.models import F, Q, Count
from rest_framework.decorators import api_view, authentication_classes
from collections import defaultdict

from myapp import utils
from myapp.handler import APIResponse
from myapp.models import Classification, Book, Tag, User, Borrow
from myapp.serializers import BookSerializer, ClassificationSerializer, ListBookSerializer, DetailBookSerializer
from myapp.utils import dict_fetchall


def content_based_recommend(user_id, top_n=20):
    """
    基于内容的推荐算法
    根据用户的历史行为（借阅、收藏、心愿单）提取偏好特征，推荐相似特征的图书
    
    参数:
        user_id: 用户ID
        top_n: 返回推荐图书数量
    
    返回:
        推荐图书的QuerySet
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Book.objects.none()
    
    # 1. 获取用户历史偏好数据
    # 借阅记录（包括已还和未还的）
    borrows = Borrow.objects.filter(user=user)
    borrowed_books = [borrow.book for borrow in borrows if borrow.book]
    
    # 收藏的图书
    collected_books = user.collect_books.all()
    
    # 心愿单图书
    wish_books = user.wish_books.all()
    
    # 合并所有用户感兴趣的图书
    user_books = list(set(list(borrowed_books) + list(collected_books) + list(wish_books)))
    
    # 如果用户没有任何历史数据，返回空（或者可以返回热门图书）
    if not user_books:
        return Book.objects.none()
    
    # 2. 提取用户偏好特征
    preferred_classifications = set()
    preferred_tags = set()
    preferred_authors = set()
    
    for book in user_books:
        # 分类偏好（包括父分类）
        if book.classification:
            preferred_classifications.add(book.classification.id)
            # 如果有父分类，也加入
            if book.classification.pid and book.classification.pid > 0:
                preferred_classifications.add(book.classification.pid)
        
        # 标签偏好
        book_tags = book.tag.all()
        preferred_tags.update([tag.id for tag in book_tags])
        
        # 作者偏好
        if book.author:
            preferred_authors.add(book.author)
    
    # 3. 获取用户已接触过的图书ID（避免重复推荐）
    user_book_ids = [book.id for book in user_books]
    
    # 4. 计算推荐分数
    # 获取所有未接触过的图书
    candidate_books = Book.objects.filter(status='0').exclude(id__in=user_book_ids)
    
    # 计算每本书的推荐分数
    book_scores = []
    
    for book in candidate_books:
        score = 0
        
        # 分类匹配（权重：3分）
        if book.classification:
            if book.classification.id in preferred_classifications:
                score += 3
            # 父分类匹配
            elif book.classification.pid and book.classification.pid in preferred_classifications:
                score += 2
        
        # 标签匹配（权重：每个标签2分）
        book_tag_ids = set([tag.id for tag in book.tag.all()])
        common_tags = book_tag_ids & preferred_tags
        score += len(common_tags) * 2
        
        # 作者匹配（权重：2分）
        if book.author and book.author in preferred_authors:
            score += 2
        
        # 如果分数大于0，加入推荐列表
        if score > 0:
            book_scores.append((book.id, score))
    
    # 5. 按分数排序
    book_scores.sort(key=lambda x: x[1], reverse=True)
    
    # 6. 获取推荐图书ID列表
    recommended_book_ids = [book_id for book_id, _ in book_scores[:top_n]]
    
    # 7. 保持排序顺序返回QuerySet
    if recommended_book_ids:
        # 使用Case和When来保持排序
        from django.db.models import Case, When, IntegerField
        preserved = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(recommended_book_ids)])
        return Book.objects.filter(id__in=recommended_book_ids).order_by(preserved)
    else:
        return Book.objects.none()


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        keyword = request.GET.get("keyword", None)
        c = request.GET.get("c", None)
        tag = request.GET.get("tag", None)
        sort = request.GET.get("sort", 'recent')

        # 排序方式
        order = '-create_time'
        if sort == 'recent':
            order = '-create_time'
        elif sort == 'hot':
            order = '-pv'
        elif sort == 'recommend':
            # 基于内容的推荐算法
            # 尝试从请求中获取用户ID（如果用户已登录）
            user_id = request.GET.get('userId', None)
            if user_id:
                try:
                    user_id = int(user_id)
                    books = content_based_recommend(user_id, top_n=50)
                    if books.exists():
                        serializer = ListBookSerializer(books, many=True)
                        return APIResponse(code=0, msg='推荐成功', data=serializer.data)
                    else:
                        # 如果用户没有历史数据，返回热门图书
                        books = Book.objects.filter(status='0').order_by('-pv')[:50]
                        serializer = ListBookSerializer(books, many=True)
                        return APIResponse(code=0, msg='推荐成功（基于热门）', data=serializer.data)
                except (ValueError, User.DoesNotExist):
                    # 用户ID无效，使用热门排序
                    order = '-pv'
            else:
                # 未登录用户，使用热门排序
                order = '-pv'

        if keyword:
            books = Book.objects.filter(title__contains=keyword).order_by(order)
        elif c and int(c) > -1:
            ids = [c]
            classifications = Classification.objects.filter(pid=c)
            serializer = ClassificationSerializer(classifications, many=True)
            subData = serializer.data
            for item in subData:
                # 添加二级分类的id
                ids.append(item['id'])
            print(ids)

            books = Book.objects.filter(classification_id__in=ids).order_by(order)

        elif tag:
            tag = Tag.objects.get(id=tag)
            print(tag)
            books = tag.book_set.all().order_by(order)
        else:
            books = Book.objects.all().defer('wish').order_by(order)

        serializer = ListBookSerializer(books, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def detail(request):
    try:
        pk = request.GET.get('id', -1)
        # 先检查图书是否存在
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    if request.method == 'GET':
        # 原子性地将pv字段加1（在数据库层面执行，避免并发问题）
        Book.objects.filter(pk=pk).update(pv=F('pv') + 1)
        # 重新获取更新后的图书对象（包含更新后的pv值）
        book.refresh_from_db()
        serializer = BookSerializer(book)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def increaseWishCount(request):
    try:
        pk = request.GET.get('id', -1)
        book = Book.objects.get(pk=pk)
        # wish_count加1
        book.wish_count = book.wish_count + 1
        book.save()
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    serializer = BookSerializer(book)
    return APIResponse(code=0, msg='操作成功', data=serializer.data)

@api_view(['POST'])
def increaseRecommendCount(request):
    try:
        pk = request.GET.get('id', -1)
        book = Book.objects.get(pk=pk)
        # recommend_count加1
        book.recommend_count = book.recommend_count + 1
        book.save()
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    serializer = BookSerializer(book)
    return APIResponse(code=0, msg='操作成功', data=serializer.data)

@api_view(['POST'])
def addWishUser(request):
    try:
        username = request.GET.get('username', None)
        bookId = request.GET.get('bookId', None)

        if username and bookId:
            user = User.objects.get(username=username)
            book = Book.objects.get(pk=bookId)

            if user not in book.wish.all():
                book.wish.add(user)
                book.wish_count += 1
                book.save()

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')

    serializer = BookSerializer(book)
    return APIResponse(code=0, msg='操作成功', data=serializer.data)

@api_view(['POST'])
def removeWishUser(request):
    try:
        username = request.GET.get('username', None)
        bookId = request.GET.get('bookId', None)

        if username and bookId:
            user = User.objects.get(username=username)
            book = Book.objects.get(pk=bookId)

            if user in book.wish.all():
                book.wish.remove(user)
                book.wish_count -= 1
                book.save()

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')

    return APIResponse(code=0, msg='操作成功')

@api_view(['GET'])
def getWishBookList(request):
    try:
        username = request.GET.get('username', None)
        if username:
            user = User.objects.get(username=username)
            books = user.wish_books.all()
            serializer = ListBookSerializer(books, many=True)
            return APIResponse(code=0, msg='操作成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='username不能为空')

    except Exception as e:
        utils.log_error(request, '操作失败' + str(e))
        return APIResponse(code=1, msg='获取心愿单失败')


@api_view(['POST'])
def addCollectUser(request):
    try:
        username = request.GET.get('username', None)
        bookId = request.GET.get('bookId', None)

        if username and bookId:
            user = User.objects.get(username=username)
            book = Book.objects.get(pk=bookId)

            if user not in book.collect.all():
                book.collect.add(user)
                book.collect_count += 1
                book.save()

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')

    serializer = DetailBookSerializer(book)
    return APIResponse(code=0, msg='操作成功', data=serializer.data)


@api_view(['POST'])
def removeCollectUser(request):
    try:
        username = request.GET.get('username', None)
        bookId = request.GET.get('bookId', None)

        if username and bookId:
            user = User.objects.get(username=username)
            book = Book.objects.get(pk=bookId)

            if user in book.collect.all():
                book.collect.remove(user)
                book.collect_count -= 1
                book.save()

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')

    return APIResponse(code=0, msg='操作成功')


@api_view(['GET'])
def getCollectBookList(request):
    try:
        username = request.GET.get('username', None)
        if username:
            user = User.objects.get(username=username)
            books = user.collect_books.all()
            serializer = ListBookSerializer(books, many=True)
            return APIResponse(code=0, msg='操作成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='username不能为空')

    except Exception as e:
        utils.log_error(request, '操作失败' + str(e))
        return APIResponse(code=1, msg='获取收藏失败')


