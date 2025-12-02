# Create your views here.
import uuid
from datetime import datetime
from django.conf import settings
from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import TokenAuthtication
from myapp.handler import APIResponse
from myapp.models import User, RechargeOrder, OpLog
from myapp import utils


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def create(request):
    """
    模拟充值接口
    1元 = 10积分
    注意：仅限开发/测试环境使用，生产环境应禁用
    """
    # 环境判断：生产环境禁用模拟充值
    if not settings.DEBUG:
        return APIResponse(code=1, msg='生产环境不允许模拟充值，请使用真实支付渠道')
    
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
    
    # 生成订单号
    order_no = f"R{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
    
    # 计算获得的积分：1元 = 10积分
    points = int(amount * 10)
    
    try:
        # 创建充值记录
        recharge_order = RechargeOrder.objects.create(
            order_no=order_no,
            user=user,
            amount=amount,
            points=points,
            status='paid',  # 模拟充值直接标记为已支付
            payment_type='simulated',
            is_simulated=True,
            pay_time=timezone.now()
        )
        
        # 更新用户积分
        if user.score is None:
            user.score = 0
        user.score = user.score + points
        user.save(update_fields=['score'])
        
        # 记录操作日志
        try:
            OpLog.objects.create(
                re_url=request.path,
                re_method=request.method,
                re_ip=utils.get_ip(request),
                re_content=f'模拟充值：订单号{order_no}，金额{amount}元，获得积分{points}',
                re_time=timezone.now()
            )
        except Exception as e:
            # 日志记录失败不影响充值流程
            print(f'操作日志记录失败: {e}')
        
        return APIResponse(code=0, msg='充值成功', data={
            'order_no': order_no,
            'amount': amount,
            'points': points,
            'total_score': user.score
        })
        
    except Exception as e:
        utils.log_error(request, f'充值失败: {str(e)}')
        return APIResponse(code=1, msg=f'充值失败：{str(e)}')

