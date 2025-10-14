from django.db import models

class Visita(models.Model):
    nombre = models.CharField(max_length=100)
    fecha = models.DateTimeField(auto_now_add=True)
    contador = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.nombre} - {self.contador}"


class Foto(models.Model):
    visita = models.ForeignKey(Visita, on_delete=models.CASCADE)
    imagen = models.ImageField(upload_to='fotos/')
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Foto de {self.visita.nombre} - {self.fecha.strftime('%Y-%m-%d %H:%M:%S')}"
