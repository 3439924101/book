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
    创建充值订单接口（待支付状态）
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
        # 创建充值订单（待支付状态）
        recharge_order = RechargeOrder.objects.create(
            order_no=order_no,
            user=user,
            amount=amount,
            points=points,
            status='pending',  # 待支付状态
            payment_type='simulated',
            is_simulated=True,
            pay_time=None  # 未支付
        )
        
        # 记录操作日志
        try:
            OpLog.objects.create(
                re_url=request.path,
                re_method=request.method,
                re_ip=utils.get_ip(request),
                re_content=f'创建充值订单：订单号{order_no}，金额{amount}元',
                re_time=timezone.now()
            )
        except Exception as e:
            print(f'操作日志记录失败: {e}')
        
        return APIResponse(code=0, msg='订单创建成功', data={
            'order_no': order_no,
            'order_id': recharge_order.id,
            'amount': amount,
            'points': points,
            'status': 'pending'
        })
        
    except Exception as e:
        utils.log_error(request, f'创建订单失败: {str(e)}')
        return APIResponse(code=1, msg=f'创建订单失败：{str(e)}')


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def pay(request):
    """
    模拟支付接口
    可以模拟支付成功或失败
    """
    if not settings.DEBUG:
        return APIResponse(code=1, msg='生产环境不允许模拟充值')
    
    data = request.data.copy()
    order_id = data.get('order_id', None)
    order_no = data.get('order_no', None)
    simulate_fail = data.get('simulate_fail', False)  # 是否模拟支付失败
    
    if not order_id and not order_no:
        return APIResponse(code=1, msg='参数错误：缺少订单ID或订单号')
    
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    # 查找订单
    if order_id:
        try:
            order = RechargeOrder.objects.get(id=order_id, user=user)
        except RechargeOrder.DoesNotExist:
            return APIResponse(code=1, msg='订单不存在')
    else:
        try:
            order = RechargeOrder.objects.get(order_no=order_no, user=user)
        except RechargeOrder.DoesNotExist:
            return APIResponse(code=1, msg='订单不存在')
    
    # 检查订单状态
    if order.status == 'paid':
        return APIResponse(code=1, msg='订单已支付，请勿重复支付')
    if order.status == 'cancelled':
        return APIResponse(code=1, msg='订单已取消，无法支付')
    
    # 模拟支付处理（延迟1秒模拟支付过程）
    import time
    time.sleep(1)
    
    if simulate_fail:
        # 模拟支付失败
        order.status = 'failed'
        order.save(update_fields=['status'])
        
        OpLog.objects.create(
            re_url=request.path,
            re_method=request.method,
            re_ip=utils.get_ip(request),
            re_content=f'模拟支付失败：订单号{order.order_no}',
            re_time=timezone.now()
        )
        
        return APIResponse(code=1, msg='支付失败（模拟）', data={
            'order_no': order.order_no,
            'status': 'failed'
        })
    else:
        # 支付成功
        order.status = 'paid'
        order.pay_time = timezone.now()
        order.save(update_fields=['status', 'pay_time'])
        
        # 更新用户积分
        if user.score is None:
            user.score = 0
        user.score = user.score + order.points
        user.save(update_fields=['score'])
        
        OpLog.objects.create(
            re_url=request.path,
            re_method=request.method,
            re_ip=utils.get_ip(request),
            re_content=f'模拟支付成功：订单号{order.order_no}，金额{order.amount}元，获得积分{order.points}',
            re_time=timezone.now()
        )
        
        return APIResponse(code=0, msg='支付成功', data={
            'order_no': order.order_no,
            'amount': float(order.amount),
            'points': order.points,
            'total_score': user.score,
            'status': 'paid'
        })


@api_view(['GET'])
@authentication_classes([TokenAuthtication])
def list_api(request):
    """
    获取当前用户的充值记录列表
    """
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    orders = RechargeOrder.objects.filter(user=user).order_by('-create_time')
    
    from myapp.serializers import RechargeOrderSerializer
    serializer = RechargeOrderSerializer(orders, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
@authentication_classes([TokenAuthtication])
def detail(request):
    """
    获取订单详情
    """
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    order_id = request.GET.get('order_id', None)
    order_no = request.GET.get('order_no', None)
    
    if not order_id and not order_no:
        return APIResponse(code=1, msg='参数错误：缺少订单ID或订单号')
    
    try:
        if order_id:
            order = RechargeOrder.objects.get(id=order_id, user=user)
        else:
            order = RechargeOrder.objects.get(order_no=order_no, user=user)
    except RechargeOrder.DoesNotExist:
        return APIResponse(code=1, msg='订单不存在')
    
    from myapp.serializers import RechargeOrderSerializer
    serializer = RechargeOrderSerializer(order)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([TokenAuthtication])
def cancel(request):
    """
    取消订单
    """
    try:
        user = request.user
    except AttributeError:
        return APIResponse(code=1, msg='用户未登录')
    
    data = request.data.copy()
    order_id = data.get('order_id', None)
    order_no = data.get('order_no', None)
    
    if not order_id and not order_no:
        return APIResponse(code=1, msg='参数错误：缺少订单ID或订单号')
    
    try:
        if order_id:
            order = RechargeOrder.objects.get(id=order_id, user=user)
        else:
            order = RechargeOrder.objects.get(order_no=order_no, user=user)
    except RechargeOrder.DoesNotExist:
        return APIResponse(code=1, msg='订单不存在')
    
    # 检查订单状态
    if order.status == 'paid':
        return APIResponse(code=1, msg='已支付的订单无法取消')
    if order.status == 'cancelled':
        return APIResponse(code=1, msg='订单已取消')
    
    # 取消订单
    order.status = 'cancelled'
    order.save(update_fields=['status'])
    
    OpLog.objects.create(
        re_url=request.path,
        re_method=request.method,
        re_ip=utils.get_ip(request),
        re_content=f'取消充值订单：订单号{order.order_no}',
        re_time=timezone.now()
    )
    
    return APIResponse(code=0, msg='订单已取消', data={
        'order_no': order.order_no,
        'status': 'cancelled'
    })

