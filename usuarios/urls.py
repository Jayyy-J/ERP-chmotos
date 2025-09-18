from django.urls import path
from .views import VistaLogin, VistaLogout

# El nombre 'login' es referenciado en settings.py (LOGIN_URL)
urlpatterns = [
    path('login/', VistaLogin.as_view(), name='login'),
    path('logout/', VistaLogout.as_view(), name='logout'),
]
