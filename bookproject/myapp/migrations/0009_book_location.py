# Generated migration for adding location field to Book model

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0008_rating'),
    ]

    operations = [
        migrations.AddField(
            model_name='book',
            name='location',
            field=models.CharField(blank=True, default='四层B区93号', max_length=100, null=True, verbose_name='摆放位置'),
        ),
    ]

