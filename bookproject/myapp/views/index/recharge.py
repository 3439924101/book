# Create your views here.
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import TokenAuthtication
from myapp.handler import APIResponse
from myapp.models import User
from myapp import utils


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def create(request):
    """
    充值接口
    1元 = 10积分
    """
    data = request.data.copy()
    amount = data.get('amount', None)
    
    if amount is None:
        return APIResponse(code=1, msg='参数错误：缺少充值金额')
    
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        return APIResponse(code=1, msg='参数错误：充值金额格式不正确')
    
    if amount <= 0:
        return APIResponse(code=1, msg='充值金额必须大于0')
    
    if amount > 10000:
        return APIResponse(code=1, msg='单次充值金额不能超过10000元')
    
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    # 计算获得的积分：1元 = 10积分
    points = int(amount * 10)
    
    # 更新用户积分
    if user.score is None:
        user.score = 0
    user.score = user.score + points
    user.save(update_fields=['score'])
    
    return APIResponse(code=0, msg='充值成功', data={
        'amount': amount,
        'points': points,
        'total_score': user.score
    })

