from django.contrib import admin

from .models import Receita


@admin.register(Receita)
class ReceitaAdmin(admin.ModelAdmin):
    list_display = ["titulo", "categoria", "tempo_preparo", "autor", "data_criacao"]
    list_filter = ["categoria"]
    search_fields = ["titulo", "ingredientes"]
