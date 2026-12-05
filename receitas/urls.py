"""CONTROLLER: mapeamento entre URLs e views."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.EntrarView.as_view(), name="login"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("logout/", views.sair, name="logout"),
    path("receitas/nova/", views.receita_criar, name="receita_criar"),
    path("receitas/<int:pk>/", views.receita_detalhe, name="receita_detalhe"),
    path("receitas/<int:pk>/editar/", views.receita_editar, name="receita_editar"),
    path("receitas/<int:pk>/excluir/", views.receita_excluir, name="receita_excluir"),
    path("perfil/", views.meu_perfil, name="perfil"),
    path("usuarios/<str:username>/", views.perfil_publico, name="perfil_publico"),
    path("usuarios/<str:username>/editar/", views.perfil_editar, name="perfil_editar"),
]
