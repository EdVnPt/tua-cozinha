"""MODEL: estrutura dos dados persistidos no SQLite."""
import unicodedata

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


def normalizar(texto):
    """Remove acentos e diferenças de maiúsculas, para facilitar a busca."""
    decomposto = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()


class Receita(models.Model):
    class Categoria(models.TextChoices):
        DOCES = "doces", "Doces"
        SALGADOS = "salgados", "Salgados"
        RAPIDAS = "rapidas", "Rápidas"
        SAUDAVEL = "saudavel", "Saudável"

    titulo = models.CharField("título", max_length=120)
    categoria = models.CharField("categoria", max_length=20, choices=Categoria.choices)
    tempo_preparo = models.PositiveIntegerField(
        "tempo de preparo (min)",
        validators=[MinValueValidator(1), MaxValueValidator(10080)],
    )
    ingredientes = models.TextField("ingredientes", max_length=5000)
    modo_preparo = models.TextField("modo de preparo", max_length=10000)
    imagem_url = models.URLField("URL da imagem", max_length=500, blank=True)
    data_criacao = models.DateTimeField("criada em", auto_now_add=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="receitas",
    )
    # Campo auxiliar: o SQLite não ignora acentos em buscas
    texto_busca = models.TextField(editable=False, blank=True)

    class Meta:
        ordering = ["-data_criacao"]
        verbose_name = "receita"
        verbose_name_plural = "receitas"

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        self.texto_busca = normalizar(f"{self.titulo}\n{self.ingredientes}")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("receita_detalhe", args=[self.pk])

    def lista_ingredientes(self):
        """Um ingrediente por linha, ignorando linhas vazias."""
        return [linha.strip() for linha in self.ingredientes.splitlines() if linha.strip()]
