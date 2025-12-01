# -*- coding:utf-8 -*-
import time
import json

from django.utils.deprecation import MiddlewareMixin

from myapp import utils
from myapp.serializers import OpLogSerializer


class OpLogs(MiddlewareMixin):

    def process_request(self, request):
        # 将数据存储在request对象上，而不是实例变量，避免并发请求互相覆盖
        request._op_log_start_time = time.time()

        re_ip = utils.get_ip(request)
        re_method = request.method
        re_content = request.GET if re_method == 'GET' else request.POST
        if re_content:
            re_content = json.dumps(re_content)
        else:
            re_content = None

        request._op_log_data = {
            're_url': request.path,
            're_method': re_method,
            're_ip': re_ip,
            # 're_content': re_content,
        }

    def process_response(self, request, response):
        # 从request对象获取数据，确保每个请求的数据独立
        if hasattr(request, '_op_log_start_time') and hasattr(request, '_op_log_data'):
            # 耗时毫秒/ms
            end_time = time.time()
            access_time = end_time - request._op_log_start_time
            request._op_log_data['access_time'] = round(access_time * 1000)

            # 入库
            serializer = OpLogSerializer(data=request._op_log_data)
            if serializer.is_valid():
                serializer.save()

        return response
