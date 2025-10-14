from django.shortcuts import render, redirect
from django.http import HttpResponseNotFound
from .models import Visita
from django.core.files.base import ContentFile
import base64
# Define tu clave secreta para acceder
CLAVE_SECRETA = "te quiero"

def index(request):
    """
    Página de inicio donde se solicita la clave.
    Solo permite 2 visitas por sesión.
    """
    if request.method == "POST":
        clave = request.POST.get("clave")
        visitas = request.session.get('visitas', 0) + 1
        request.session['visitas'] = visitas

        # Limitar a 2 visitas por sesión
        if visitas > 2:
            return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

        # Verificar clave
        if clave != CLAVE_SECRETA:
            return render(request, 'index.html', {'error': 'Clave incorrecta'})

        # Crear registro de visita
        visita = Visita.objects.create(nombre=f"Acceso {visitas}")
        request.session['visita_id'] = visita.id
        request.session['fotos_tomadas'] = 0  # inicializamos contador de fotos

        return redirect('contenido')

    return render(request, 'index.html')


def contenido(request):
    """
    Página de contenido donde se toma la foto automáticamente.
    Limita a 2 fotos por sesión.
    """
    visitas = request.session.get('visitas', 0)
    if visitas > 2:
        return HttpResponseNotFound("<h1>Error 404 - Página no disponible</h1>")

    visita_id = request.session.get('visita_id')
    if not visita_id:
        return redirect('index')

    visita = Visita.objects.get(id=visita_id)

    fotos_tomadas = request.session.get('fotos_tomadas', 0)

    if request.method == "POST":
        foto_data = request.POST.get("foto")
        if foto_data and fotos_tomadas < 2:
            format, imgstr = foto_data.split(';base64,')
            ext = format.split('/')[-1]
            data = ContentFile(base64.b64decode(imgstr), name=f"{visita.nombre}_{fotos_tomadas+1}.{ext}")

            # Guardamos la foto en el registro de la visita
            visita.foto = data
            visita.save()
            fotos_tomadas += 1
            request.session['fotos_tomadas'] = fotos_tomadas
            return redirect('contenido')

    context = {
        'visita': visita,
        'fotos_tomadas': fotos_tomadas
    } 
    return render(request, 'contenido.html', context)
