"""
创建管理员用户的Django管理命令

使用方法:
    py manage.py createadmin
    py manage.py createadmin --username admin --password admin123
"""
from django.core.management.base import BaseCommand
from myapp.models import User
from myapp.utils import bcrypt_hash


class Command(BaseCommand):
    help = '创建管理员用户'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='管理员用户名',
            default=None,
        )
        parser.add_argument(
            '--password',
            type=str,
            help='管理员密码',
            default=None,
        )

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']

        # 如果没有提供用户名和密码，则交互式输入
        if not username:
            username = input('请输入管理员用户名: ').strip()
        if not password:
            password = input('请输入管理员密码: ').strip()

        if not username or not password:
            self.stdout.write(self.style.ERROR('用户名和密码不能为空！'))
            return

        # 检查用户名是否已存在
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'用户名 "{username}" 已存在！'))
            return

        # 创建管理员用户
        # role='0' 表示管理员，status='0' 表示正常状态
        user = User.objects.create(
            username=username,
            password=bcrypt_hash(password),  # 使用bcrypt加密密码
            role='0',  # '0' 表示管理员
            status='0',  # '0' 表示正常状态
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'成功创建管理员用户！\n'
                f'用户名: {username}\n'
                f'密码: {password}\n'
                f'角色: 管理员\n'
                f'状态: 正常'
            )
        )

