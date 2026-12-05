from django.contrib import admin

from .models import Categoria, Receita


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nome", "slug"]
    prepopulated_fields = {"slug": ["nome"]}


@admin.register(Receita)
class ReceitaAdmin(admin.ModelAdmin):
    list_display = ["titulo", "tempo_preparo", "autor", "data_criacao"]
    list_filter = ["categorias"]
    filter_horizontal = ["categorias"]
    search_fields = ["titulo", "ingredientes"]