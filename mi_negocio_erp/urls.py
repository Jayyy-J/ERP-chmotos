"""
Configuración de URLs para mi_negocio_erp

El `urlpatterns` enruta las URLs a las vistas. Para más información, consulta:
    https://docs.djangoproject.com/en/stable/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Rutas del panel de administración de Django
    path('admin/', admin.site.urls),

    # Rutas para la gestión de usuarios (login, logout, etc.)
    # Se accederá a ellas a través de /cuentas/login, /cuentas/logout, etc.
    path('cuentas/', include('usuarios.urls')),

    # Rutas para la aplicación principal de gestión (dashboard, ventas, etc.)
    # Esto hace que el dashboard sea la página de inicio del sitio.
    path('', include('gestion.urls')),
]
