from rest_framework import serializers
from django.utils import timezone

from myapp.models import Book, Classification, Tag, User, Comment, CommentLike, Record, LoginLog, Borrow, BorrowLog, OpLog, Banner, \
    Ad, Notice, ErrorLog, Address, RechargeOrder


class ClassificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classification
        fields = '__all__'


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    # 额外字段
    classification_title = serializers.ReadOnlyField(source='classification.title')

    class Meta:
        model = Book
        fields = '__all__'

class DetailBookSerializer(serializers.ModelSerializer):
    # 额外字段
    classification_title = serializers.ReadOnlyField(source='classification.title')
    tag = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        # 排除多对多字段
        exclude = ('wish', 'collect',)

class UpdateBookSerializer(serializers.ModelSerializer):
    # 额外字段
    classification_title = serializers.ReadOnlyField(source='classification.title')

    class Meta:
        model = Book
        # 排除多对多字段
        exclude = ('wish', 'collect',)

class ListBookSerializer(serializers.ModelSerializer):
    # 额外字段
    classification_title = serializers.ReadOnlyField(source='classification.title')

    class Meta:
        model = Book
        # 排除字段
        exclude = ('wish', 'collect', 'description',)


class UserSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = User
        fields = '__all__'
        # exclude = ('password',)


class UserPublicProfileSerializer(serializers.ModelSerializer):
    """用户公开信息序列化器（用于展示其他用户的信息）"""
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    book_age = serializers.SerializerMethodField()
    
    def get_book_age(self, obj):
        """计算书龄"""
        if not obj.create_time:
            return ''
        from datetime import datetime
        now = datetime.now(obj.create_time.tzinfo) if obj.create_time.tzinfo else datetime.now()
        diff_time = now - obj.create_time
        diff_days = diff_time.days
        
        if diff_days < 0:
            return '刚刚注册'
        if diff_days == 0:
            return '今天注册'
        if diff_days < 30:
            return f'书龄 {diff_days} 天'
        
        diff_months = diff_days // 30
        if diff_months < 12:
            return f'书龄 {diff_months} 个月'
        
        years = diff_months // 12
        months = diff_months % 12
        if months == 0:
            return f'书龄 {years} 年'
        else:
            return f'书龄 {years} 年 {months} 个月'
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'avatar', 'mobile', 'email', 'description', 
                  'gender', 'create_time', 'book_age', 'is_private']


class CommentSerializer(serializers.ModelSerializer):
    comment_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    # 额外字段
    title = serializers.ReadOnlyField(source='book.title')
    username = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()
    parent_username = serializers.SerializerMethodField()
    parent_user_id = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()

    def get_username(self, obj):
        return obj.user.username if obj.user else None
    
    def get_user_avatar(self, obj):
        if obj.user and obj.user.avatar:
            # FileField 返回的是 File 对象，需要使用 .name 获取文件路径字符串
            try:
                avatar_name = obj.user.avatar.name
                # 确保返回的是字符串路径，且不为空
                if avatar_name:
                    # 返回完整路径，包含 /upload/ 前缀
                    avatar_path = str(avatar_name)
                    if not avatar_path.startswith('/upload/'):
                        avatar_path = '/upload/' + avatar_path
                    return avatar_path
                return None
            except (AttributeError, ValueError, Exception):
                return None
        return None
    
    def get_parent_username(self, obj):
        """获取被回复的用户名"""
        if obj.parent_comment and obj.parent_comment.user:
            return obj.parent_comment.user.username
        return None
    
    def get_parent_user_id(self, obj):
        """获取被回复的用户ID"""
        if obj.parent_comment and obj.parent_comment.user:
            return obj.parent_comment.user.id
        return None
    
    def get_user_id(self, obj):
        """获取评论用户的ID"""
        return obj.user.id if obj.user else None
    
    def get_replies(self, obj):
        """递归获取所有回复"""
        replies = obj.replies.all().select_related('user', 'parent_comment__user').order_by('comment_time')
        # 传递上下文（包含当前用户ID）给嵌套的序列化器
        return CommentSerializer(replies, many=True, context=self.context).data
    
    def get_is_liked(self, obj):
        """检查当前用户是否已推荐这条评论"""
        try:
            request = self.context.get('request')
            if request and hasattr(request, 'user') and request.user and not request.user.is_anonymous:
                return CommentLike.objects.filter(user=request.user, comment=obj).exists()
            # 如果没有request，尝试从context中获取userId
            userId = self.context.get('userId')
            if userId:
                # 确保 userId 是整数类型
                try:
                    userId_int = int(userId)
                    return CommentLike.objects.filter(user_id=userId_int, comment=obj).exists()
                except (ValueError, TypeError):
                    return False
            return False
        except Exception as e:
            # 如果 CommentLike 表不存在（迁移未执行），返回 False
            print(f"检查推荐状态错误: {str(e)}")
            return False
    
    def to_representation(self, instance):
        """重写序列化方法，包含父评论内容"""
        data = super().to_representation(instance)
        # 如果有关联的父评论，添加父评论的完整信息
        if instance.parent_comment:
            parent_data = {
                'id': instance.parent_comment.id,
                'content': instance.parent_comment.content,
                'user_id': instance.parent_comment.user.id if instance.parent_comment.user else None,
                'username': instance.parent_comment.user.username if instance.parent_comment.user else None,
                'book': instance.parent_comment.book.id if instance.parent_comment.book else None
            }
            data['parent_comment'] = parent_data
        return data

    class Meta:
        model = Comment
        fields = ['id', 'content', 'comment_time', 'like_count', 'book', 'user', 'user_id', 'parent_comment',
                  'title', 'username', 'user_avatar', 'parent_username', 'parent_user_id', 'replies', 'is_read', 'is_liked']


class RecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = Record
        fields = '__all__'


class LoginLogSerializer(serializers.ModelSerializer):
    log_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = LoginLog
        fields = '__all__'


class OpLogSerializer(serializers.ModelSerializer):
    re_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = OpLog
        fields = '__all__'


class RechargeOrderSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    pay_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = RechargeOrder
        fields = '__all__'


class ErrorLogSerializer(serializers.ModelSerializer):
    log_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = ErrorLog
        fields = '__all__'


class BorrowSerializer(serializers.ModelSerializer):
    borrow_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    expect_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    return_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    # extra
    username = serializers.ReadOnlyField(source='user.username')
    title = serializers.ReadOnlyField(source='book.title')
    cover = serializers.FileField(source='book.cover', required=False)
    price = serializers.ReadOnlyField(source='book.price')
    book_location = serializers.ReadOnlyField(source='book.location', default='四层B区93号')
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Borrow
        fields = '__all__'

    def get_is_overdue(self, obj):
        if obj.status != '1' or not obj.expect_time:
            return False
        return obj.expect_time < timezone.now()


class BorrowLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowLog
        fields = '__all__'


class BannerSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)
    # extra
    title = serializers.ReadOnlyField(source='book.title')

    class Meta:
        model = Banner
        fields = '__all__'


class AdSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = Ad
        fields = '__all__'


class NoticeSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = Notice
        fields = '__all__'


class AddressSerializer(serializers.ModelSerializer):
    create_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S', required=False)

    class Meta:
        model = Address
        fields = '__all__'
