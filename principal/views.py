from django.shortcuts import render, redirect
from django.http import HttpResponseNotFound
from .models import Visita, Foto
from django.core.files.base import ContentFile
import base64
from django.utils import timezone

# Clave secreta para acceder
CLAVE_SECRETA = "te quiero"  # cámbiala por la que quieras

def index(request):
    if request.method == "POST":
        clave = request.POST.get("clave")  # input de clave
        visitas = request.session.get('visitas', 0) + 1
        request.session['visitas'] = visitas

        # Limitar a 2 visitas por sesión
        if visitas > 2:
            return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

        # Verificar la clave
        if clave != CLAVE_SECRETA:
            return render(request, 'index.html', {'error': 'Clave incorrecta'})

        # Guardar visita en la base de datos
        visita = Visita.objects.create(nombre=f"Acceso {visitas}")
        request.session['visita_id'] = visita.id
        request.session['fotos_tomadas'] = 0  # iniciar contador de fotos

        return redirect('contenido')

    return render(request, 'index.html')


def contenido(request):
    # Controlar fotos tomadas y fin de sesión
    fotos_tomadas = request.session.get('fotos_tomadas', 0)
    fin_sesion = request.session.get('fin_sesion')

    if fotos_tomadas >= 2 and fin_sesion and timezone.now() >= fin_sesion:
        return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

    visita_id = request.session.get('visita_id')
    if not visita_id:
        return redirect('index')

    visita = Visita.objects.get(id=visita_id)

    if request.method == "POST":
        foto_data = request.POST.get("foto")
        if foto_data and fotos_tomadas < 2:
            # Convertir Base64 a archivo
            format, imgstr = foto_data.split(';base64,') 
            ext = format.split('/')[-1]
            data = ContentFile(base64.b64decode(imgstr), name=f"foto_{fotos_tomadas+1}.{ext}")

            # Guardar la foto
            Foto.objects.create(visita=visita, imagen=data)

            # Actualizar contador de fotos en sesión
            fotos_tomadas += 1
            request.session['fotos_tomadas'] = fotos_tomadas

            # Si es la segunda foto, fijar fin de sesión (1 minuto)
            if fotos_tomadas >= 2:
                request.session['fin_sesion'] = timezone.now() + timezone.timedelta(minutes=1)

        return redirect('contenido')

    return render(request, 'contenido.html', {'fotos_tomadas': fotos_tomadas})
