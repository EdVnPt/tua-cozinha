from django.db import migrations, models

CATEGORIAS = [
    ("doces", "Doces"),
    ("salgados", "Salgados"),
    ("rapidas", "Rápidas"),
    ("saudavel", "Saudável"),
    ("bebidas", "Bebidas"),
    ("lanches", "Lanches"),
]


def copiar_categorias(apps, schema_editor):
    Categoria = apps.get_model("receitas", "Categoria")
    Receita = apps.get_model("receitas", "Receita")
    for slug, nome in CATEGORIAS:
        Categoria.objects.get_or_create(slug=slug, defaults={"nome": nome})
    for receita in Receita.objects.all():
        antiga = Categoria.objects.filter(slug=receita.categoria).first()
        if antiga:
            receita.categorias.add(antiga)


class Migration(migrations.Migration):

    dependencies = [
        ("receitas", "0002_remove_receita_imagem_url_receita_imagem"),
    ]

    operations = [
        migrations.CreateModel(
            name="Categoria",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=40, unique=True, verbose_name="nome")),
                ("slug", models.SlugField(max_length=40, unique=True)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.AddField(
            model_name="receita",
            name="categorias",
            field=models.ManyToManyField(related_name="receitas", to="receitas.categoria", verbose_name="categorias"),
        ),
        migrations.RunPython(copiar_categorias, migrations.RunPython.noop),
        migrations.RemoveField(model_name="receita", name="categoria"),
    ]