
import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Receita',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('titulo', models.CharField(max_length=120, verbose_name='título')),
                ('categoria', models.CharField(choices=[('doces', 'Doces'), ('salgados', 'Salgados'), ('rapidas', 'Rápidas'), ('saudavel', 'Saudável')], max_length=20, verbose_name='categoria')),
                ('tempo_preparo', models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(10080)], verbose_name='tempo de preparo (min)')),
                ('ingredientes', models.TextField(max_length=5000, verbose_name='ingredientes')),
                ('modo_preparo', models.TextField(max_length=10000, verbose_name='modo de preparo')),
                ('imagem_url', models.URLField(blank=True, max_length=500, verbose_name='URL da imagem')),
                ('data_criacao', models.DateTimeField(auto_now_add=True, verbose_name='criada em')),
                ('texto_busca', models.TextField(blank=True, editable=False)),
                ('autor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='receitas', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'receita',
                'verbose_name_plural': 'receitas',
                'ordering': ['-data_criacao'],
            },
        ),
    ]
