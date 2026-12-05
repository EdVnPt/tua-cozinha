"""Testes dos principais requisitos: python manage.py test"""
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .forms import ReceitaForm
from .models import Categoria, Receita

DADOS = {
    "titulo": "Pão de Açúcar",
    "tempo_preparo": 30,
    "ingredientes": "Farinha\nAçúcar",
    "modo_preparo": "Misture tudo e leve ao forno.",
}


class ReceitaTests(TestCase):
    def setUp(self):
        self.dona = User.objects.create_user("dona", password="Senha-forte-123")
        self.outro = User.objects.create_user("outro", password="Senha-forte-123")
        doces = Categoria.objects.get(slug="doces")
        bebidas = Categoria.objects.get(slug="bebidas")
        self.dados = {**DADOS, "categorias": [doces.pk, bebidas.pk]}
        self.receita = Receita.objects.create(autor=self.dona, **DADOS)
        self.receita.categorias.add(doces, bebidas)

    def test_paginas_publicas_abrem(self):
        for url in [reverse("home"), reverse("login"), reverse("cadastro"),
                    self.receita.get_absolute_url()]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_criar_exige_login(self):
        resposta = self.client.get(reverse("receita_criar"))
        self.assertRedirects(resposta, "/login/?next=/receitas/nova/")

    def test_paginas_protegidas_abrem_para_a_dona(self):
        self.client.force_login(self.dona)
        pk = self.receita.pk
        for url in [reverse("receita_criar"), reverse("perfil_editar", args=["dona"]),
                    reverse("receita_editar", args=[pk]),
                    reverse("receita_excluir", args=[pk])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_criar_editar_excluir(self):
        self.client.force_login(self.dona)
        self.client.post(reverse("receita_criar"), {**self.dados, "titulo": "Bolo"})
        bolo = Receita.objects.get(titulo="Bolo")
        self.assertEqual(bolo.categorias.count(), 2)
        self.client.post(reverse("receita_editar", args=[bolo.pk]), {**self.dados, "titulo": "Torta"})
        bolo.refresh_from_db()
        self.assertEqual(bolo.titulo, "Torta")
        self.client.post(reverse("receita_excluir", args=[bolo.pk]))
        self.assertFalse(Receita.objects.filter(pk=bolo.pk).exists())

    def test_outro_usuario_nao_altera(self):
        self.client.force_login(self.outro)
        pk = self.receita.pk
        self.client.post(reverse("receita_editar", args=[pk]), {**self.dados, "titulo": "Invadida"})
        self.client.post(reverse("receita_excluir", args=[pk]))
        self.receita.refresh_from_db()
        self.assertEqual(self.receita.titulo, DADOS["titulo"])

    def test_validacao(self):
        for campo, valor in [("titulo", "    "), ("tempo_preparo", 0), ("categorias", []),
                             ("modo_preparo", "<script>alert(1)</script>")]:
            form = ReceitaForm({**self.dados, campo: valor})
            self.assertFalse(form.is_valid())
            self.assertIn(campo, form.errors)

    def test_filtro_por_categoria(self):
        resposta = self.client.get(reverse("home"), {"categoria": "bebidas"})
        self.assertContains(resposta, DADOS["titulo"])
        resposta = self.client.get(reverse("home"), {"categoria": "lanches"})
        self.assertNotContains(resposta, DADOS["titulo"])

    def test_busca_sem_acento_e_parcial_htmx(self):
        resposta = self.client.get(reverse("home"), {"q": "ACUCAR"}, headers={"HX-Request": "true"})
        self.assertContains(resposta, DADOS["titulo"])
        self.assertNotContains(resposta, "<html")

    def test_cadastro_gera_hash(self):
        self.client.post(reverse("cadastro"), {
            "username": "novo", "first_name": "Ana", "last_name": "Silva",
            "email": "ana@example.com",
            "password1": "Senha-forte-123", "password2": "Senha-forte-123",
        })
        usuario = User.objects.get(username="novo")
        self.assertNotEqual(usuario.password, "Senha-forte-123")
        self.assertTrue(usuario.check_password("Senha-forte-123"))

    def test_perfil_publico_e_permissao(self):
        publico = reverse("perfil_publico", args=["dona"])
        self.assertContains(self.client.get(publico), DADOS["titulo"])
        self.client.force_login(self.outro)
        resposta = self.client.get(reverse("perfil_editar", args=["dona"]))
        self.assertEqual(resposta.status_code, 403)

    def test_arquivo_que_nao_e_imagem(self):
        falso = SimpleUploadedFile("foto.png", b"isto nao e imagem", content_type="image/png")
        form = ReceitaForm(self.dados, {"imagem": falso})
        self.assertIn("imagem", form.errors)