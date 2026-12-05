"""Formulários e regras de validação."""
import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import UploadedFile

from .models import Receita

PADRAO_PERIGOSO = re.compile(r"<[/!?]?[a-z]|javascript\s*:|data\s*:\s*text/html", re.IGNORECASE)


def validar_texto(valor, campo, minimo=1):
    """Remove espaços das pontas, exige conteúdo e bloqueia HTML/scripts."""
    valor = (valor or "").replace("\x00", "").strip()
    if not valor:
        raise forms.ValidationError(f"Preencha {campo}. Apenas espaços não são aceitos.")
    if PADRAO_PERIGOSO.search(valor):
        raise forms.ValidationError(f"Não use HTML ou scripts em {campo}.")
    if len(valor) < minimo:
        raise forms.ValidationError(f"Escreva pelo menos {minimo} caracteres em {campo}.")
    return valor


class BootstrapMixin:
    """Aplica as classes do Bootstrap e destaca campos com erro."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if isinstance(campo.widget, forms.CheckboxSelectMultiple):
                classe = "form-check-input me-1"
            elif isinstance(campo.widget, forms.Select):
                classe = "form-select"
            else:
                classe = "form-control"
            campo.widget.attrs["class"] = classe

    def full_clean(self):
        super().full_clean()
        for nome in self.errors:
            if nome in self.fields:
                attrs = self.fields[nome].widget.attrs
                attrs["class"] = f"{attrs.get('class', '')} is-invalid"


class ReceitaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Receita
        fields = ["titulo", "categorias", "tempo_preparo", "imagem", "ingredientes", "modo_preparo"]
        widgets = {
            "categorias": forms.CheckboxSelectMultiple(),
            "ingredientes": forms.Textarea(attrs={"rows": 6, "placeholder": "Um ingrediente por linha"}),
            "modo_preparo": forms.Textarea(attrs={"rows": 8}),
            "imagem": forms.ClearableFileInput(attrs={"accept": ".png,.jpg,.jpeg,.webp,.gif"}),
        }
        error_messages = {
            "titulo": {"required": "Informe o título da receita."},
            "categorias": {"required": "Escolha pelo menos uma categoria."},
            "tempo_preparo": {"required": "Informe o tempo de preparo."},
            "ingredientes": {"required": "Liste os ingredientes."},
            "modo_preparo": {"required": "Descreva o modo de preparo."},
        }

    def clean_titulo(self):
        return validar_texto(self.cleaned_data.get("titulo"), "o título", minimo=3)

    def clean_ingredientes(self):
        return validar_texto(self.cleaned_data.get("ingredientes"), "os ingredientes", minimo=3)

    def clean_modo_preparo(self):
        return validar_texto(self.cleaned_data.get("modo_preparo"), "o modo de preparo", minimo=10)

    def clean_tempo_preparo(self):
        tempo = self.cleaned_data.get("tempo_preparo")
        if tempo is None or tempo <= 0:
            raise forms.ValidationError("O tempo de preparo deve ser maior que zero.")
        if tempo > 10080:
            raise forms.ValidationError("O tempo máximo é de 10080 minutos (7 dias).")
        return tempo

    def clean_imagem(self):
        imagem = self.cleaned_data.get("imagem")
        if isinstance(imagem, UploadedFile) and imagem.size > 5 * 1024 * 1024:
            raise forms.ValidationError("A imagem deve ter no máximo 5 MB.")
        return imagem


class DadosPessoaisMixin:
    """Validações compartilhadas entre cadastro e perfil."""

    def clean_first_name(self):
        return validar_texto(self.cleaned_data.get("first_name"), "o nome", minimo=2)

    def clean_last_name(self):
        return validar_texto(self.cleaned_data.get("last_name"), "o sobrenome", minimo=2)

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not email:
            raise forms.ValidationError("Informe um e-mail.")
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Este e-mail já está em uso.")
        return email


class CadastroForm(BootstrapMixin, DadosPessoaisMixin, UserCreationForm):
    first_name = forms.CharField(label="Nome", max_length=150)
    last_name = forms.CharField(label="Sobrenome", max_length=150)
    email = forms.EmailField(label="E-mail")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = ""


class LoginForm(BootstrapMixin, AuthenticationForm):
    error_messages = {
        "invalid_login": "Usuário ou senha incorretos.",
        "inactive": "Esta conta está desativada.",
    }


class PerfilForm(BootstrapMixin, DadosPessoaisMixin, forms.ModelForm):
    first_name = forms.CharField(label="Nome", max_length=150)
    last_name = forms.CharField(label="Sobrenome", max_length=150)
    email = forms.EmailField(label="E-mail")

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


class SenhaForm(BootstrapMixin, PasswordChangeForm):
    """Troca de senha: exige a senha atual e aplica os validadores do Django."""