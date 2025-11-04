"""
Django settings for core project.
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
# ----------------------------------------------------------------------
# CRÍTICO: DEFINICIÓN DE BASE_DIR AL INICIO PARA EVITAR NAMEERROR
BASE_DIR = Path(__file__).resolve().parent.parent
# ----------------------------------------------------------------------


# Quick-start development settings - unsuitable for production
# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-yd(@e1wh-cig(y!)ga28(z89wsn0e4@w=+7k-vlqq=ababu*p-'

DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost'] # Ajuste de seguridad local


# Application definition

INSTALLED_APPS = [
    # Nota: Usamos django.contrib.admin por defecto
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Aplicaciones del Proyecto
    'vehiculos',
    'simple_history',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # CRÍTICO: Añadir la ruta BASE_DIR / 'templates'
        'DIRS': [BASE_DIR / 'templates'], 
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'


# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'es-ar'

TIME_ZONE = 'America/Argentina/Buenos_Aires'

USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)

# -------------------------------------------------------------------
# CONFIGURACIÓN DE ESTILOS Y ARCHIVOS (FINAL)
# -------------------------------------------------------------------

# 1. Archivos Estáticos (CSS, JS)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'static_root' 

# CRÍTICO: Directorios donde Django DEBE buscar archivos estáticos adicionales.
STATICFILES_DIRS = [
    BASE_DIR / "vehiculos/static", # <-- Ruta para que Django encuentre custom.css
]

# 2. Archivos de Medios (Documentos subidos por el usuario)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media_root' 

# CRÍTICO: Inyectar CSS personalizado para anular el tema oscuro de Django 5.x
ADMIN_EXTRA_CSS = {'all': ('admin/css/custom.css',)}


# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'