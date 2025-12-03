import datetime
import hashlib
import bcrypt

from rest_framework.views import exception_handler

from myapp.serializers import ErrorLogSerializer


def md5value(key):
    """
    MD5加密函数（保留用于兼容旧数据）
    新用户密码应使用bcrypt_hash
    """
    input_name = hashlib.md5()
    input_name.update(key.encode("utf-8"))
    md5str = (input_name.hexdigest()).lower()
    print('计算md5:', md5str)
    return md5str


def bcrypt_hash(password):
    """
    使用bcrypt加密密码
    """
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def bcrypt_check(password, hashed):
    """
    使用bcrypt验证密码
    """
    try:
        password_bytes = password.encode('utf-8')
        hashed_bytes = hashed.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def check_password(password, stored_password):
    """
    密码验证函数，支持MD5和bcrypt两种格式
    优先使用bcrypt验证，如果失败则尝试MD5（兼容旧数据）
    如果MD5验证成功，会自动升级为bcrypt
    """
    # 先尝试bcrypt验证（新格式）
    if bcrypt_check(password, stored_password):
        return True, False  # (验证成功, 是否需要升级)
    
    # 尝试MD5验证（旧格式，兼容）
    md5_hash = md5value(password)
    if md5_hash == stored_password.lower():
        return True, True  # (验证成功, 需要升级为bcrypt)
    
    return False, False  # (验证失败, 不需要升级)


def dict_fetchall(cursor):  # cursor是执行sql_str后的记录，作入参
    columns = [col[0] for col in cursor.description]  # 得到域的名字col[0]，组成List
    return [
        dict(zip(columns, row)) for row in cursor.fetchall()
    ]


def get_ip(request):
    """
    获取请求者的IP信息
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_ua(request):
    """
    获取请求者的IP信息
    """
    ua = request.META.get('HTTP_USER_AGENT')
    return ua[0:200]


def getWeekDays():
    """
    获取近一周的日期
    """
    week_days = []
    now = datetime.datetime.now()
    for i in range(7):
        day = now - datetime.timedelta(days=i)
        week_days.append(day.strftime('%Y-%m-%d %H:%M:%S.%f')[:10])
    week_days.reverse()  # 逆序
    return week_days


def get_monday():
    """
    获取本周周一日期
    """
    now = datetime.datetime.now()
    monday = now - datetime.timedelta(now.weekday())
    return monday.strftime('%Y-%m-%d %H:%M:%S.%f')[:10]


def log_error(request, content):
    """
    记录错误日志
    """
    ip = get_ip(request)
    method = request.method
    url = request.path

    data = {
        'ip': ip,
        'method': method,
        'url': url,
        'content': content
    }

    # 入库
    serializer = ErrorLogSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
