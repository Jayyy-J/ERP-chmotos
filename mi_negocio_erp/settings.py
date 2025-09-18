"""
Configuración de Django para el proyecto mi_negocio_erp.
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/stable/howto/deployment/checklist/

# ¡ADVERTENCIA DE SEGURIDAD! No ejecutes esto en producción con debug activado.
# ¡ADVERTENCIA DE SEGURIDAD! Mantén la clave secreta utilizada en producción en secreto.
SECRET_KEY = 'django-insecure-a-reemplazar-en-produccion'

DEBUG = True

ALLOWED_HOSTS = []


# Definición de Aplicaciones

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Mis aplicaciones
    'usuarios',
    'gestion',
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

ROOT_URLCONF = 'mi_negocio_erp.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # Añadimos el directorio raíz de plantillas para que Django encuentre las plantillas de cada app.
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'mi_negocio_erp.wsgi.application'


# Base de Datos
# https://docs.djangoproject.com/en/stable/ref/settings/#databases

# --- Configuración para desarrollo local (SQLite) ---
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# --- EJEMPLO DE CONFIGURACIÓN PARA PRODUCCIÓN EN HOSTINGER (MySQL) ---
# Para usar en producción, comenta la configuración de SQLite de arriba y descomenta esta.
# Reemplaza 'nombre_db', 'usuario_db', 'contraseña_db' y 'host_db' con tus credenciales de Hostinger.
#
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': 'nombre_db',      # El nombre de tu base de datos en Hostinger
#         'USER': 'usuario_db',      # Tu usuario de la base de datos
#         'PASSWORD': 'contraseña_db',# La contraseña del usuario
#         'HOST': 'host_db',         # Generalmente 'localhost' o una IP proporcionada por Hostinger
#         'PORT': '3306',            # El puerto de MySQL, generalmente 3306
#         'OPTIONS': {
#             'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
#         },
#     }
# }


# Validación de Contraseñas
# https://docs.djangoproject.com/en/stable/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# Internacionalización
# https://docs.djangoproject.com/en/stable/topics/i18n/

LANGUAGE_CODE = 'es-es'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Archivos Estáticos (CSS, JavaScript, Imágenes)
# https://docs.djangoproject.com/en/stable/howto/static-files/

STATIC_URL = 'static/'
# STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles') # Descomentar para producción

# Modelo de Usuario Personalizado
AUTH_USER_MODEL = 'usuarios.Empleado'

# URLs de Autenticación
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'


# Tipo de campo de clave primaria predeterminado
# https://docs.djangoproject.com/en/stable/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
