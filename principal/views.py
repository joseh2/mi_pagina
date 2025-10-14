from django.shortcuts import render

from django.shortcuts import render, redirect
from django.http import HttpResponseNotFound
from .models import Visita
from django.core.files.base import ContentFile
import base64

def index(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        visitas = request.session.get('visitas', 0) + 1
        request.session['visitas'] = visitas

        if visitas > 2:
            return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

        visita = Visita.objects.create(nombre=nombre)
        request.session['visita_id'] = visita.id
        return redirect('contenido')

    return render(request, 'index.html')


def contenido(request):
    if request.session.get('visitas', 0) > 2:
        return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

    visita_id = request.session.get('visita_id')
    visita = Visita.objects.get(id=visita_id)

    if request.method == "POST":
        foto_data = request.POST.get("foto")
        if foto_data:
            format, imgstr = foto_data.split(';base64,')
            data = ContentFile(base64.b64decode(imgstr), name=f"{visita.nombre}.jpg")
            visita.foto = data
            visita.save()
        return redirect('contenido')

    return render(request, 'contenido.html', {"visita": visita})
