"""CONTROLLER: fluxo das requisições e regras de negócio."""
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.cache import patch_vary_headers
from django.views.decorators.http import require_POST

from .forms import CadastroForm, LoginForm, PerfilForm, ReceitaForm, SenhaForm
from .models import Categoria, Receita, normalizar

class EntrarView(LoginView):
    template_name = "login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(self.request, f"Bem-vindo(a), {self.request.user.username}!")
        return resposta

    def form_invalid(self, form):
        messages.error(self.request, "Não foi possível entrar. Confira os dados.")
        return super().form_invalid(form)


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = CadastroForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, "Conta criada com sucesso!")
            return redirect("home")
        messages.error(request, "Corrija os erros do formulário.")
    return render(request, "cadastro.html", {"form": form})


@require_POST
def sair(request):
    logout(request)
    messages.info(request, "Você saiu da sua conta.")
    return redirect("home")


def home(request):
    busca = request.GET.get("q", "").strip()[:100]
    categoria = request.GET.get("categoria", "")

    receitas = Receita.objects.select_related("autor").prefetch_related("categorias")
    if busca:
        receitas = receitas.filter(texto_busca__contains=normalizar(busca))
    if categoria:
        receitas = receitas.filter(categorias__slug=categoria)

    contexto = {
        "receitas": receitas,
        "busca": busca,
        "categoria": categoria,
        "categorias": Categoria.objects.all(),
    }
    parcial = (
        request.headers.get("HX-Request") == "true"
        and request.headers.get("HX-History-Restore-Request") != "true"
    )
    resposta = render(request, "_lista_receitas.html" if parcial else "home.html", contexto)
    patch_vary_headers(resposta, ["HX-Request"])
    return resposta


def receita_detalhe(request, pk):
    receita = get_object_or_404(Receita.objects.select_related("autor"), pk=pk)
    return render(request, "receita_detalhe.html", {"receita": receita})


@login_required
def receita_criar(request):
    form = ReceitaForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if form.is_valid():
            receita = form.save(commit=False)
            receita.autor = request.user
            receita.save()
            form.save_m2m()
            messages.success(request, "Receita criada com sucesso!")
            return redirect(receita)
        messages.error(request, "Não foi possível salvar. Corrija os erros.")
    return render(request, "receita_form.html", {"form": form, "editando": False})


def _negar_acesso(request, receita):
    messages.error(request, "Você só pode alterar ou excluir receitas que você criou.")
    return redirect(receita)


@login_required
def receita_editar(request, pk):
    receita = get_object_or_404(Receita, pk=pk)
    if receita.autor_id != request.user.id:
        return _negar_acesso(request, receita)

    form = ReceitaForm(request.POST or None, request.FILES or None, instance=receita)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Receita atualizada com sucesso!")
            return redirect("receita_detalhe", pk=pk)
        messages.error(request, "Não foi possível salvar. Corrija os erros.")
    contexto = {"form": form, "editando": True, "receita_id": pk}
    return render(request, "receita_form.html", contexto)


@login_required
def receita_excluir(request, pk):
    receita = get_object_or_404(Receita, pk=pk)
    if receita.autor_id != request.user.id:
        return _negar_acesso(request, receita)

    if request.method == "POST":
        receita.delete()
        messages.success(request, "Receita excluída com sucesso!")
        return redirect("perfil")
    return render(request, "receita_confirmar_exclusao.html", {"receita": receita})


@login_required
def meu_perfil(request):
    return redirect("perfil_publico", username=request.user.username)


def perfil_publico(request, username):
    dono = get_object_or_404(User, username=username, is_active=True)
    contexto = {"dono": dono, "receitas": dono.receitas.select_related("autor")}
    return render(request, "perfil.html", contexto)


@login_required
def perfil_editar(request, username):
    if request.user.username != username:
        raise PermissionDenied

    acao = request.POST.get("acao")
    usuario = User.objects.get(pk=request.user.pk)
    perfil_form = PerfilForm(request.POST if acao == "dados" else None, instance=usuario)
    senha_form = SenhaForm(request.user, request.POST if acao == "senha" else None)

    if request.method == "POST":
        if acao == "dados" and perfil_form.is_valid():
            perfil_form.save()
            messages.success(request, "Dados atualizados com sucesso!")
            return redirect("perfil_publico", username=username)
        if acao == "senha" and senha_form.is_valid():
            senha_form.save()
            update_session_auth_hash(request, senha_form.user)
            messages.success(request, "Senha alterada com sucesso!")
            return redirect("perfil_publico", username=username)
        messages.error(request, "Não foi possível salvar. Corrija os erros.")

    contexto = {"perfil_form": perfil_form, "senha_form": senha_form}
    return render(request, "perfil_editar.html", contexto)