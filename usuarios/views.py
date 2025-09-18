from django.shortcuts import render
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy

class VistaLogin(LoginView):
    """
    Vista para el inicio de sesión de los usuarios.
    Utiliza la vista predeterminada de Django, pero especificando nuestra propia plantilla.
    """
    template_name = 'usuarios/login.html'
    # La redirección en caso de éxito se define en settings.py (LOGIN_REDIRECT_URL)

class VistaLogout(LogoutView):
    """
    Vista para el cierre de sesión.
    La redirección en caso de éxito se define en settings.py (LOGOUT_REDIRECT_URL)
    """
    pass # No necesita configuración adicional

# Nota sobre el registro:
# La lógica para el registro de nuevos empleados (usuarios) se implementará en las vistas
# de la aplicación 'gestion', ya que es una acción restringida a ciertos roles
# (Dueño, Administrador de Local) y no una página pública.
