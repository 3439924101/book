# Create your views here.
from rest_framework.decorators import api_view, authentication_classes
from django.db.models import Prefetch

from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import Comment
from myapp.permission.permission import isDemoAdminUser
from myapp.serializers import CommentSerializer


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        bookId = request.GET.get("bookId", None)
        order = request.GET.get("order", 'recent')

        if bookId:
            if order == 'recent':
                orderBy = '-comment_time'
            else:
                orderBy = '-like_count'

            # 只获取顶级评论（没有父评论的评论）
            comments = Comment.objects.select_related("book", "user").filter(
                book=bookId,
                parent_comment__isnull=True
            ).prefetch_related(
                Prefetch('replies', queryset=Comment.objects.select_related('user', 'parent_comment__user').order_by('comment_time'))
            ).order_by(orderBy)
            # print(comments)
            serializer = CommentSerializer(comments, many=True)
            return APIResponse(code=0, msg='查询成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='bookId不能为空')

@api_view(['GET'])
def list_my_comment(request):
    if request.method == 'GET':
        userId = request.GET.get("userId", None)
        order = request.GET.get("order", 'recent')

        if userId:
            if order == 'recent':
                orderBy = '-comment_time'
            else:
                orderBy = '-like_count'

            comments = Comment.objects.select_related("book", "user").filter(user=userId).order_by(orderBy)
            # print(comments)
            serializer = CommentSerializer(comments, many=True)
            return APIResponse(code=0, msg='查询成功', data=serializer.data)
        else:
            return APIResponse(code=1, msg='userId不能为空')

@api_view(['POST'])
def create(request):
    # 处理父评论ID
    data = request.data.copy()
    parent_comment_id = data.get('parent_comment')
    if parent_comment_id:
        try:
            parent_comment = Comment.objects.get(id=parent_comment_id)
            data['parent_comment'] = parent_comment.id
        except Comment.DoesNotExist:
            return APIResponse(code=1, msg='父评论不存在')
    
    serializer = CommentSerializer(data=data)
    if serializer.is_valid():
        comment = serializer.save()
        # 如果是回复，默认标记为未读
        if parent_comment_id:
            comment.is_read = False
            comment.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def delete(request):
    try:
        comment_id = request.GET.get('id') or request.data.get('id')
        user_id = request.GET.get('userId') or request.data.get('userId')
        
        if not comment_id:
            return APIResponse(code=1, msg='评论ID不能为空')
        
        if not user_id:
            return APIResponse(code=1, msg='用户ID不能为空')
        
        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return APIResponse(code=1, msg='评论不存在')
        
        # 检查是否是评论所有者
        if str(comment.user.id) != str(user_id):
            return APIResponse(code=1, msg='只能删除自己的评论')
        
        # 删除评论（级联删除会同时删除所有回复）
        comment.delete()
        return APIResponse(code=0, msg='删除成功')
    except Exception as e:
        print(f"删除评论错误: {str(e)}")
        return APIResponse(code=1, msg='删除失败: ' + str(e))


@api_view(['POST'])
def like(request):
    try:
        commentId = request.GET.get('commentId')
        comment = Comment.objects.get(pk=commentId)
        comment.like_count += 1
        comment.save()
    except Comment.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    return APIResponse(code=0, msg='推荐成功')


@api_view(['GET'])
def list_replies_to_me(request):
    """获取回复我的评论"""
    if request.method == 'GET':
        userId = request.GET.get("userId", None)
        
        if not userId:
            return APIResponse(code=1, msg='userId不能为空')
        
        # 获取所有回复我的评论（parent_comment的用户是我）
        replies = Comment.objects.select_related("book", "user", "parent_comment__user", "parent_comment__book").filter(
            parent_comment__user_id=userId
        ).order_by('-comment_time')
        
        serializer = CommentSerializer(replies, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def mark_as_read(request):
    """标记回复为已读"""
    try:
        comment_id = request.GET.get('id') or request.data.get('id')
        user_id = request.GET.get('userId') or request.data.get('userId')
        
        if not comment_id:
            return APIResponse(code=1, msg='评论ID不能为空')
        
        if not user_id:
            return APIResponse(code=1, msg='用户ID不能为空')
        
        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return APIResponse(code=1, msg='评论不存在')
        
        # 检查是否是回复我的评论
        if not comment.parent_comment or str(comment.parent_comment.user.id) != str(user_id):
            return APIResponse(code=1, msg='只能标记回复自己的评论')
        
        comment.is_read = True
        comment.save()
        return APIResponse(code=0, msg='标记成功')
    except Exception as e:
        print(f"标记已读错误: {str(e)}")
        return APIResponse(code=1, msg='标记失败: ' + str(e))
