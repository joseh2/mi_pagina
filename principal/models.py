from django.db import models


class Visita(models.Model):
    nombre = models.CharField(max_length=100)
    foto = models.ImageField(upload_to='fotos/', null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    contador = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.nombre} - {self.contador}"
