# Create your views here.
from rest_framework.decorators import api_view, authentication_classes

from myapp.auth.authentication import AdminTokenAuthtication
from myapp.handler import APIResponse
from myapp.models import RechargeOrder
from myapp.serializers import RechargeOrderSerializer


@api_view(['GET'])
def list_api(request):
    if request.method == 'GET':
        keyword = request.GET.get("keyword", '')
        username = request.GET.get("username", '')
        
        # 构建查询
        orders = RechargeOrder.objects.select_related("user").all()
        
        # 按用户名搜索
        if username:
            orders = orders.filter(user__username__contains=username)
        
        # 按订单号搜索
        if keyword:
            orders = orders.filter(order_no__contains=keyword)
        
        # 按创建时间倒序
        orders = orders.order_by('-create_time')
        
        serializer = RechargeOrderSerializer(orders, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)














