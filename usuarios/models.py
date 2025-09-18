from django.db import models
from django.contrib.auth.models import AbstractUser

# Para evitar referencias circulares, usaremos el nombre del modelo 'gestion.Sucursal' como string.

class Rol(models.Model):
    """
    Modelo para definir los roles de los empleados en el sistema.
    Los permisos específicos se pueden añadir aquí como campos Booleanos.
    """
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Rol")

    # Permisos granulares (ejemplos)
    puede_crear_usuarios = models.BooleanField(default=False, verbose_name="¿Puede crear usuarios?")
    puede_ver_contabilidad = models.BooleanField(default=False, verbose_name="¿Puede ver contabilidad?")
    puede_gestionar_inventario = models.BooleanField(default=False, verbose_name="¿Puede gestionar inventario?")
    puede_crear_cotizacion = models.BooleanField(default=False, verbose_name="¿Puede crear cotizaciones?")

    class Meta:
        verbose_name = "Rol"
        verbose_name_plural = "Roles"

    def __str__(self):
        return self.nombre

class Empleado(AbstractUser):
    """
    Modelo de usuario extendido que representa a un empleado.
    Hereda de AbstractUser para tener toda la funcionalidad de autenticación de Django.
    """
    rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Rol")
    sucursal = models.ForeignKey('gestion.Sucursal', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Sucursal")

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"

    def __str__(self):
        return self.get_full_name() if self.get_full_name() else self.username

    @property
    def sucursal_nombre(self):
        return self.sucursal.nombre if self.sucursal else "Sin sucursal"

    @property
    def rol_nombre(self):
        return self.rol.nombre if self.rol else "Sin rol"
