
import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('receitas', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='receita',
            name='imagem_url',
        ),
        migrations.AddField(
            model_name='receita',
            name='imagem',
            field=models.ImageField(blank=True, upload_to='receitas/', validators=[django.core.validators.FileExtensionValidator(['png', 'jpg', 'jpeg', 'webp', 'gif'])], verbose_name='imagem'),
        ),
    ]
