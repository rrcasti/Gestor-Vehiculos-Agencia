# --- Contenido corregido de core/urls.py ---

import os
from django.contrib import admin
from django.urls import path, include 
from django.conf import settings 
from django.conf.urls.static import static 

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # CRÍTICO: Incluir las URLs de nuestra aplicación 'vehiculos' con el namespace
    path('', include('vehiculos.urls', namespace='vehiculos')), 
]

# ----------------------------------------------------------------------
# CONFIGURACIÓN CRÍTICA PARA ARCHIVOS MEDIA/STATIC EN DESARROLLO (FASE 12)
# ----------------------------------------------------------------------
if settings.DEBUG:
    # Solo el servidor de desarrollo usa esto para servir archivos subidos
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # Esto también asegura que el CSS de admin se cargue correctamente
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# ----------------------------------------------------------------------