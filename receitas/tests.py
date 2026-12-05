"""Testes dos principais requisitos: python manage.py test"""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import ReceitaForm
from .models import Receita

DADOS = {
    "titulo": "Pão de Açúcar",
    "categoria": "doces",
    "tempo_preparo": 30,
    "imagem_url": "",
    "ingredientes": "Farinha\nAçúcar",
    "modo_preparo": "Misture tudo e leve ao forno.",
}


class ReceitaTests(TestCase):
    def setUp(self):
        self.dona = User.objects.create_user("dona", password="Senha-forte-123")
        self.outro = User.objects.create_user("outro", password="Senha-forte-123")
        self.receita = Receita.objects.create(autor=self.dona, **DADOS)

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
        for url in [reverse("receita_criar"), reverse("perfil"),
                    reverse("receita_editar", args=[pk]),
                    reverse("receita_excluir", args=[pk])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_criar_editar_excluir(self):
        self.client.force_login(self.dona)
        self.client.post(reverse("receita_criar"), {**DADOS, "titulo": "Bolo"})
        bolo = Receita.objects.get(titulo="Bolo")
        self.client.post(reverse("receita_editar", args=[bolo.pk]), {**DADOS, "titulo": "Torta"})
        bolo.refresh_from_db()
        self.assertEqual(bolo.titulo, "Torta")
        self.client.post(reverse("receita_excluir", args=[bolo.pk]))
        self.assertFalse(Receita.objects.filter(pk=bolo.pk).exists())

    def test_outro_usuario_nao_altera(self):
        self.client.force_login(self.outro)
        pk = self.receita.pk
        self.client.post(reverse("receita_editar", args=[pk]), {**DADOS, "titulo": "Invadida"})
        self.client.post(reverse("receita_excluir", args=[pk]))
        self.receita.refresh_from_db()
        self.assertEqual(self.receita.titulo, DADOS["titulo"])

    def test_validacao(self):
        for campo, valor in [("titulo", "    "), ("tempo_preparo", 0),
                             ("modo_preparo", "<script>alert(1)</script>"),
                             ("imagem_url", "javascript:alert(1)")]:
            form = ReceitaForm({**DADOS, campo: valor})
            self.assertFalse(form.is_valid())
            self.assertIn(campo, form.errors)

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
