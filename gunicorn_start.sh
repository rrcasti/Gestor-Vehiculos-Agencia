#!/bin/bash
    
# --- RUTA DEFINITIVA OBTENIDA DE HOSTINGER ---
# 1. Ruta COMPLETA del proyecto en el servidor
DJANGODIR=/home/u410801699/domains/seleccars.com.ar/public_html/gestor/GestorVentas
    
# 2. Archivo Socket para comunicación interna
SOCKFILE=/tmp/gunicorn_gestorventas.sock
    
# 3. Usuario SSH y Grupo
USER=u410801699
GROUP=www-data 
    
# Configuración de Gunicorn
NUM_WORKERS=3
DJANGO_SETTINGS_MODULE=core.settings
DJANGO_WSGI_MODULE=core.wsgi

echo "Iniciando Gunicorn..."
    
# 1. Activación del entorno virtual
source $DJANGODIR/venv/bin/activate
    
# 2. Inicia Gunicorn (con el socket para Nginx/OpenLiteSpeed)
exec $DJANGODIR/venv/bin/gunicorn ${DJANGO_WSGI_MODULE}:application \
    --workers $NUM_WORKERS \
    --user=$USER --group=$GROUP \
    --bind=unix:$SOCKFILE \
    --log-level=info \
    --log-file=-