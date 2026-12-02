from django.db import models


class Filme(models.Model):
    """Representa um filme cadastrado no catálogo."""

    titulo = models.CharField(max_length=200)
    diretor = models.CharField(max_length=100)
    ano = models.IntegerField()
    assistido = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo
