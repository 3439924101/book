# Create your views here.
from django.db import connection
from django.db.models import F, Q, Count, Case, When, Value, IntegerField, FloatField
from django.db.models.functions import Cast, Coalesce, NullIf
from rest_framework.decorators import api_view, authentication_classes
from collections import defaultdict

from myapp import utils
from myapp.handler import APIResponse
from myapp.models import Classification, Book, Tag, User, Borrow
from myapp.serializers import BookSerializer, ClassificationSerializer, ListBookSerializer, DetailBookSerializer
from myapp.utils import dict_fetchall
import math


def collaborative_filtering_recommend(user_id, top_n=20):
    """
    基于物品的协同过滤推荐算法
    找到与用户喜欢的图书相似的其他图书进行推荐
    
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
    
    # 1. 构建用户-物品评分矩阵
    # 获取用户的历史行为数据
    borrows = Borrow.objects.filter(user=user)
    borrowed_books = [borrow.book for borrow in borrows if borrow.book]
    collected_books = user.collect_books.all()
    wish_books = user.wish_books.all()
    
    # 合并用户感兴趣的图书（去重）
    user_books = list(set(list(borrowed_books) + list(collected_books) + list(wish_books)))
    
    # 如果用户没有任何历史数据，返回空
    if not user_books:
        return Book.objects.none()
    
    user_book_ids = [book.id for book in user_books]
    
    # 2. 构建物品-用户矩阵（哪些用户喜欢哪些书）
    # 获取所有有用户行为的图书
    all_books_with_users = set()
    
    # 从借阅记录
    all_borrows = Borrow.objects.select_related('book', 'user').all()
    for borrow in all_borrows:
        if borrow.book and borrow.user:
            all_books_with_users.add(borrow.book.id)
    
    # 从收藏记录
    for book in Book.objects.prefetch_related('collect').all():
        if book.collect.exists():
            all_books_with_users.add(book.id)
    
    # 从心愿单
    for book in Book.objects.prefetch_related('wish').all():
        if book.wish.exists():
            all_books_with_users.add(book.id)
    
    # 3. 预计算每本书的用户集合（优化性能）
    # 获取所有候选图书（用户没接触过的）
    candidate_books = Book.objects.filter(status='0').exclude(id__in=user_book_ids)
    candidate_book_ids = list(candidate_books.values_list('id', flat=True))
    
    # 预计算每本书的用户集合（避免重复查询）
    book_users_map = {}  # {book_id: set(user_ids)}
    
    # 预加载所有相关数据
    all_borrows = Borrow.objects.select_related('book', 'user').filter(
        book_id__in=user_book_ids + candidate_book_ids
    )
    
    # 从借阅记录构建用户集合
    for borrow in all_borrows:
        if borrow.book and borrow.user:
            book_id = borrow.book.id
            if book_id not in book_users_map:
                book_users_map[book_id] = set()
            book_users_map[book_id].add(borrow.user.id)
    
    # 从收藏记录构建用户集合
    for book in Book.objects.filter(id__in=user_book_ids + candidate_book_ids).prefetch_related('collect'):
        if book.id not in book_users_map:
            book_users_map[book.id] = set()
        book_users_map[book.id].update([user.id for user in book.collect.all()])
    
    # 从心愿单构建用户集合
    for book in Book.objects.filter(id__in=user_book_ids + candidate_book_ids).prefetch_related('wish'):
        if book.id not in book_users_map:
            book_users_map[book.id] = set()
        book_users_map[book.id].update([user.id for user in book.wish.all()])
    
    # 4. 计算物品相似度
    book_similarity = {}  # {(book1_id, book2_id): similarity_score}
    
    # 对每个用户喜欢的图书，计算与其他图书的相似度
    for user_book_id in user_book_ids:
        if user_book_id not in book_users_map:
            continue
        
        users_liked_this_book = book_users_map[user_book_id]
        if not users_liked_this_book:
            continue
        
        # 计算与候选图书的相似度
        for candidate_id in candidate_book_ids:
            if candidate_id not in book_users_map:
                continue
            
            users_liked_candidate = book_users_map[candidate_id]
            if not users_liked_candidate:
                continue
            
            # 计算余弦相似度
            common_users = users_liked_this_book & users_liked_candidate
            if len(common_users) > 0:
                # 余弦相似度 = 共同用户数 / sqrt(用户数1 * 用户数2)
                similarity = len(common_users) / math.sqrt(len(users_liked_this_book) * len(users_liked_candidate))
                
                # 存储相似度
                book_similarity[(user_book_id, candidate_id)] = similarity
    
    # 5. 计算推荐分数
    # 对每个候选图书，计算推荐分数
    book_scores = defaultdict(float)
    
    for user_book_id in user_book_ids:
        for candidate_id in candidate_book_ids:
            if (user_book_id, candidate_id) in book_similarity:
                similarity = book_similarity[(user_book_id, candidate_id)]
                # 推荐分数 = 相似度（可以加权，这里简单使用相似度）
                book_scores[candidate_id] += similarity
    
    # 6. 排序并获取推荐图书
    if not book_scores:
        return Book.objects.none()
    
    # 按分数排序
    sorted_books = sorted(book_scores.items(), key=lambda x: x[1], reverse=True)
    recommended_book_ids = [book_id for book_id, _ in sorted_books[:top_n]]
    
    # 7. 保持排序顺序返回QuerySet
    if recommended_book_ids:
        from django.db.models import Case, When
        preserved = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(recommended_book_ids)])
        return Book.objects.filter(id__in=recommended_book_ids).order_by(preserved)
    else:
        return Book.objects.none()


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
    preferred_parent_classifications = set()  # 一级分类偏好（主要匹配）
    preferred_child_classifications = set()   # 二级分类偏好（精确匹配，作为加分项）
    preferred_tags = set()
    preferred_authors = set()
    
    for book in user_books:
        # 分类偏好（混合方案：优先看一级分类，保留二级分类作为加分项）
        if book.classification:
            # 如果是一级分类（pid=-1），直接加入一级分类偏好
            if book.classification.pid == -1:
                preferred_parent_classifications.add(book.classification.id)
            # 如果是二级分类（pid>0），加入一级分类偏好（主要匹配），同时记录二级分类（精确匹配）
            elif book.classification.pid and book.classification.pid > 0:
                preferred_parent_classifications.add(book.classification.pid)  # 一级分类（主要）
                preferred_child_classifications.add(book.classification.id)   # 二级分类（精确匹配，加分项）
        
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
        
        # 分类匹配（混合方案：优先看一级分类，保留二级分类作为加分项）
        if book.classification:
            # 如果候选图书是一级分类（pid=-1）
            if book.classification.pid == -1:
                # 一级分类匹配：3分（基础分）
                if book.classification.id in preferred_parent_classifications:
                    score += 3
            # 如果候选图书是二级分类（pid>0）
            elif book.classification.pid and book.classification.pid > 0:
                # 一级分类匹配：3分（基础分，主要匹配）
                if book.classification.pid in preferred_parent_classifications:
                    score += 3
                    # 二级分类精确匹配：额外+1分（加分项，提高精度）
                    if book.classification.id in preferred_child_classifications:
                        score += 1
        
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


def hybrid_recommend(user_id, top_n=20, cf_weight=0.6, content_weight=0.4):
    """
    混合推荐算法
    结合协同过滤和基于内容的推荐算法，取长补短
    
    策略：
    1. 分别获取两种算法的推荐结果
    2. 对每本书计算混合推荐分数（加权平均）
    3. 按混合分数排序并返回
    
    参数:
        user_id: 用户ID
        top_n: 返回推荐图书数量
        cf_weight: 协同过滤算法权重（默认0.6）
        content_weight: 基于内容算法权重（默认0.4）
    
    返回:
        推荐图书的QuerySet
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Book.objects.none()
    
    # 1. 获取协同过滤推荐结果
    cf_books = collaborative_filtering_recommend(user_id, top_n=top_n * 2)  # 获取更多候选
    cf_book_scores = {}
    if cf_books.exists():
        # 为协同过滤的推荐结果分配分数（按顺序，越靠前分数越高）
        cf_book_list = list(cf_books)
        max_cf_score = len(cf_book_list)
        for idx, book in enumerate(cf_book_list):
            # 分数从高到低：第一个最高分，最后一个最低分
            cf_book_scores[book.id] = (max_cf_score - idx) / max_cf_score if max_cf_score > 0 else 0
    
    # 2. 获取基于内容的推荐结果
    content_books = content_based_recommend(user_id, top_n=top_n * 2)  # 获取更多候选
    content_book_scores = {}
    if content_books.exists():
        # 为基于内容的推荐结果分配分数（按顺序，越靠前分数越高）
        content_book_list = list(content_books)
        max_content_score = len(content_book_list)
        for idx, book in enumerate(content_book_list):
            # 分数从高到低：第一个最高分，最后一个最低分
            content_book_scores[book.id] = (max_content_score - idx) / max_content_score if max_content_score > 0 else 0
    
    # 3. 合并两种算法的推荐结果
    all_recommended_book_ids = set()
    if cf_book_scores:
        all_recommended_book_ids.update(cf_book_scores.keys())
    if content_book_scores:
        all_recommended_book_ids.update(content_book_scores.keys())
    
    if not all_recommended_book_ids:
        return Book.objects.none()
    
    # 4. 计算混合推荐分数
    hybrid_scores = {}
    for book_id in all_recommended_book_ids:
        cf_score = cf_book_scores.get(book_id, 0)  # 如果没有协同过滤分数，则为0
        content_score = content_book_scores.get(book_id, 0)  # 如果没有基于内容分数，则为0
        
        # 加权平均：混合分数 = 协同过滤分数 × 权重1 + 基于内容分数 × 权重2
        hybrid_score = cf_score * cf_weight + content_score * content_weight
        hybrid_scores[book_id] = hybrid_score
    
    # 5. 按混合分数排序
    sorted_books = sorted(hybrid_scores.items(), key=lambda x: x[1], reverse=True)
    recommended_book_ids = [book_id for book_id, _ in sorted_books[:top_n]]
    
    # 6. 保持排序顺序返回QuerySet
    if recommended_book_ids:
        from django.db.models import Case, When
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
        price_filter = request.GET.get("price_filter", None)  # 'free' 或 'paid'
        price_sort = request.GET.get("price_sort", None)  # 'asc' 升序 或 'desc' 降序

        # 排序方式
        order = '-create_time'
        if sort == 'recent':
            order = '-create_time'
        elif sort == 'hot':
            order = '-pv'
        elif sort == 'recommend':
            # 推荐算法（支持协同过滤、基于内容和混合推荐三种）
            # 尝试从请求中获取用户ID（如果用户已登录）
            user_id = request.GET.get('userId', None)
            # 获取推荐算法类型（默认使用混合推荐）
            recommend_type = request.GET.get('recommendType', 'hybrid')  # 'collaborative'、'content' 或 'hybrid'
            
            if user_id:
                try:
                    user_id = int(user_id)
                    
                    # 根据推荐类型选择算法
                    if recommend_type == 'content':
                        # 使用基于内容的推荐算法
                        books = content_based_recommend(user_id, top_n=50)
                        msg = '推荐成功（基于内容）'
                    elif recommend_type == 'collaborative':
                        # 使用协同过滤推荐算法
                        books = collaborative_filtering_recommend(user_id, top_n=50)
                        msg = '推荐成功（协同过滤）'
                    else:
                        # 使用混合推荐算法（默认）
                        books = hybrid_recommend(user_id, top_n=50)
                        msg = '推荐成功（混合推荐）'
                    
                    # 应用价格筛选
                    if price_filter == 'free':
                        books = books.filter(Q(price__isnull=True) | Q(price='') | Q(price='0'))
                    elif price_filter == 'paid':
                        books = books.exclude(Q(price__isnull=True) | Q(price='') | Q(price='0'))
                    
                    # 应用分类筛选
                    if c and int(c) > -1:
                        ids = [c]
                        classifications = Classification.objects.filter(pid=c)
                        serializer = ClassificationSerializer(classifications, many=True)
                        subData = serializer.data
                        for item in subData:
                            # 添加二级分类的id
                            ids.append(item['id'])
                        books = books.filter(classification_id__in=ids)
                    
                    # 应用标签筛选
                    if tag:
                        try:
                            tag_obj = Tag.objects.get(id=tag)
                            books = books.filter(tag=tag_obj)
                        except Tag.DoesNotExist:
                            pass
                    
                    if books.exists():
                        serializer = ListBookSerializer(books, many=True)
                        return APIResponse(code=0, msg=msg, data=serializer.data)
                    else:
                        # 如果用户没有历史数据，返回热门图书
                        books = Book.objects.filter(status='0')
                        # 应用价格筛选
                        if price_filter == 'free':
                            books = books.filter(Q(price__isnull=True) | Q(price='') | Q(price='0'))
                        elif price_filter == 'paid':
                            books = books.exclude(Q(price__isnull=True) | Q(price='') | Q(price='0'))
                        
                        # 应用分类筛选
                        if c and int(c) > -1:
                            ids = [c]
                            classifications = Classification.objects.filter(pid=c)
                            serializer = ClassificationSerializer(classifications, many=True)
                            subData = serializer.data
                            for item in subData:
                                # 添加二级分类的id
                                ids.append(item['id'])
                            books = books.filter(classification_id__in=ids)
                        
                        # 应用标签筛选
                        if tag:
                            try:
                                tag_obj = Tag.objects.get(id=tag)
                                books = books.filter(tag=tag_obj)
                            except Tag.DoesNotExist:
                                pass
                        
                        books = books.order_by('-pv')[:50]
                        serializer = ListBookSerializer(books, many=True)
                        return APIResponse(code=0, msg='推荐成功（基于热门）', data=serializer.data)
                except (ValueError, User.DoesNotExist):
                    # 用户ID无效，使用热门排序
                    order = '-pv'
            else:
                # 未登录用户，使用热门排序
                order = '-pv'

        # 基础查询集
        books = Book.objects.filter(status='0')  # 只显示上架的图书
        
        # 价格筛选
        from django.db.models import Q
        if price_filter == 'free':
            # 免费：价格为0或null或空字符串
            books = books.filter(Q(price__isnull=True) | Q(price='') | Q(price='0'))
        elif price_filter == 'paid':
            # 付费：价格大于0（排除null、空字符串和'0'）
            books = books.exclude(Q(price__isnull=True) | Q(price='') | Q(price='0'))
        
        # 关键字搜索
        if keyword:
            books = books.filter(title__contains=keyword)
        # 分类筛选
        elif c and int(c) > -1:
            ids = [c]
            classifications = Classification.objects.filter(pid=c)
            serializer = ClassificationSerializer(classifications, many=True)
            subData = serializer.data
            for item in subData:
                # 添加二级分类的id
                ids.append(item['id'])
            print(ids)
            books = books.filter(classification_id__in=ids)
        # 标签筛选
        elif tag:
            tag_obj = Tag.objects.get(id=tag)
            print(tag_obj)
            books = books.filter(tag=tag_obj)
        
        # 应用排序
        if price_sort:
            # 价格排序：将price字段转换为数字进行排序
            # 使用数据库的CAST函数将字符串转换为数字
            # MySQL使用DECIMAL，SQLite使用REAL，PostgreSQL使用NUMERIC
            try:
                # 尝试MySQL/SQLite兼容的语法
                if price_sort == 'asc':
                    # 升序：按价格升序
                    books = books.extra(
                        select={'price_numeric': "CAST(COALESCE(NULLIF(price, ''), '0') AS DECIMAL(10,2))"}
                    ).order_by('price_numeric', 'id')
                elif price_sort == 'desc':
                    # 降序：按价格降序
                    books = books.extra(
                        select={'price_numeric': "CAST(COALESCE(NULLIF(price, ''), '0') AS DECIMAL(10,2))"}
                    ).order_by('-price_numeric', 'id')
            except Exception as e:
                # 如果DECIMAL不支持，尝试REAL（SQLite）
                print(f"Price sort error: {e}, trying REAL")
                try:
                    if price_sort == 'asc':
                        books = books.extra(
                            select={'price_numeric': "CAST(COALESCE(NULLIF(price, ''), '0') AS REAL)"}
                        ).order_by('price_numeric', 'id')
                    elif price_sort == 'desc':
                        books = books.extra(
                            select={'price_numeric': "CAST(COALESCE(NULLIF(price, ''), '0') AS REAL)"}
                        ).order_by('-price_numeric', 'id')
                except Exception as e2:
                    # 如果都失败，使用普通排序
                    print(f"Price sort fallback error: {e2}, using default order")
                    books = books.order_by(order)
        else:
            # 普通排序
            books = books.order_by(order)

        serializer = ListBookSerializer(books, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    return None


@api_view(['GET'])
def detail(request):
    try:
        pk = request.GET.get('id', -1)
        # 先检查图书是否存在
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')

    # 检查图书是否已下架
    if book.status == '1':
        error_msg = f'图书已下架：图书ID={pk}，书名={book.title}'
        utils.log_error(request, error_msg)
        return APIResponse(code=1, msg='该图书已下架，无法查看')

    if request.method == 'GET':
        # 原子性地将pv字段加1（在数据库层面执行，避免并发问题）
        Book.objects.filter(pk=pk).update(pv=F('pv') + 1)
        # 重新获取更新后的图书对象（包含更新后的pv值）
        book.refresh_from_db()
        serializer = DetailBookSerializer(book)
        data = serializer.data
        
        # 检查当前用户是否已加入心愿单/已收藏
        username = request.GET.get('username', None)
        if username:
            try:
                user = User.objects.get(username=username)
                data['is_in_wishlist'] = user in book.wish.all()
                data['is_collected'] = user in book.collect.all()
            except User.DoesNotExist:
                data['is_in_wishlist'] = False
                data['is_collected'] = False
        else:
            data['is_in_wishlist'] = False
            data['is_collected'] = False
        
        return APIResponse(code=0, msg='查询成功', data=data)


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

            # 切换功能：如果已在心愿单中，则移除；如果不在，则添加
            # 注意：不管用户是否正在借阅该书，都可以使用心愿单功能
            if user in book.wish.all():
                # 移除心愿单
                book.wish.remove(user)
                book.wish_count -= 1
                book.save()
                serializer = DetailBookSerializer(book)
                data = serializer.data
                data['is_in_wishlist'] = False
                # 保留收藏状态
                data['is_collected'] = user in book.collect.all()
                return APIResponse(code=0, msg='已取消心愿单', data=data)
            else:
                # 加入心愿单
                book.wish.add(user)
                book.wish_count += 1
                book.save()
                serializer = DetailBookSerializer(book)
                data = serializer.data
                data['is_in_wishlist'] = True
                # 保留收藏状态
                data['is_collected'] = user in book.collect.all()
                return APIResponse(code=0, msg='已加入心愿单', data=data)

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    except User.DoesNotExist:
        utils.log_error(request, '用户不存在')
        return APIResponse(code=1, msg='用户不存在')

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

            # 切换功能：如果已收藏，则取消收藏；如果未收藏，则收藏
            if user in book.collect.all():
                # 取消收藏
                book.collect.remove(user)
                book.collect_count -= 1
                book.save()
                serializer = DetailBookSerializer(book)
                data = serializer.data
                data['is_collected'] = False
                # 保留心愿单状态
                data['is_in_wishlist'] = user in book.wish.all()
                return APIResponse(code=0, msg='已取消收藏', data=data)
            else:
                # 收藏
                book.collect.add(user)
                book.collect_count += 1
                book.save()
                serializer = DetailBookSerializer(book)
                data = serializer.data
                data['is_collected'] = True
                # 保留心愿单状态
                data['is_in_wishlist'] = user in book.wish.all()
                return APIResponse(code=0, msg='已收藏', data=data)

    except Book.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    except User.DoesNotExist:
        utils.log_error(request, '用户不存在')
        return APIResponse(code=1, msg='用户不存在')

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


