# Generated migration for adding is_private field to User model

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0009_book_location'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='is_private',
            field=models.BooleanField(blank=True, default=False, null=True, verbose_name='隐私设置'),
        ),
    ]

