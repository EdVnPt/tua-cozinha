"""MODEL: estrutura dos dados persistidos no SQLite."""
import unicodedata

from django.conf import settings
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from django.urls import reverse


def normalizar(texto):
    """Remove acentos e diferenças de maiúsculas, para facilitar a busca."""
    decomposto = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()


class Categoria(models.Model):
    nome = models.CharField("nome", max_length=40, unique=True)
    slug = models.SlugField(max_length=40, unique=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.nome

class Receita(models.Model):
    titulo = models.CharField("título", max_length=120)
    categorias = models.ManyToManyField(Categoria, verbose_name="categorias", related_name="receitas")
    tempo_preparo = models.PositiveIntegerField(
        "tempo de preparo (min)",
        validators=[MinValueValidator(1), MaxValueValidator(10080)],
    )
    ingredientes = models.TextField("ingredientes", max_length=5000)
    modo_preparo = models.TextField("modo de preparo", max_length=10000)
    imagem = models.ImageField(
        "imagem",
        upload_to="receitas/",
        blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif"])],
    )
    data_criacao = models.DateTimeField("criada em", auto_now_add=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="receitas",
    )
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


@receiver(pre_save, sender=Receita)
def apagar_imagem_substituida(sender, instance, **kwargs):
    antiga = sender.objects.filter(pk=instance.pk).first() if instance.pk else None
    if antiga and antiga.imagem and antiga.imagem != instance.imagem:
        antiga.imagem.delete(save=False)


@receiver(post_delete, sender=Receita)
def apagar_imagem_excluida(sender, instance, **kwargs):
    if instance.imagem:
        instance.imagem.delete(save=False)