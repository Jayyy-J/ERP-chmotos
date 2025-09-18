from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Empleado, Rol

class EmpleadoAdmin(UserAdmin):
    """
    Personaliza la vista del modelo Empleado en el panel de administración.
    Añade los campos personalizados 'rol' y 'sucursal' a la vista de edición
    y a la lista de usuarios.
    """
    model = Empleado
    # Agrega los campos personalizados al 'fieldset' para que aparezcan en el formulario de edición.
    # Se añade una nueva sección 'Información Adicional'.
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {'fields': ('rol', 'sucursal')}),
    )
    # Agrega los campos a la lista de visualización de usuarios.
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'rol', 'sucursal')
    # Agrega filtros por rol y sucursal.
    list_filter = UserAdmin.list_filter + ('rol', 'sucursal')

# Registra el modelo Empleado con su clase Admin personalizada.
admin.site.register(Empleado, EmpleadoAdmin)

# Registra el modelo Rol para que sea gestionable.
admin.site.register(Rol)
