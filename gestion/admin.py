from django.contrib import admin
from .models import (
    Sucursal, Cliente, Producto,
    Cotizacion, DetalleCotizacion,
    OrdenVenta, DetalleVenta,
    OrdenTrabajo, RepuestoUtilizado,
    Transaccion
)

# --- Personalización de Vistas de Admin ---

class DetalleCotizacionInline(admin.TabularInline):
    model = DetalleCotizacion
    extra = 1 # Número de formularios extra para añadir detalles

@admin.register(Cotizacion)
class CotizacionAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'asesor', 'sucursal', 'total', 'estado', 'fecha_creacion')
    list_filter = ('estado', 'sucursal', 'fecha_creacion')
    search_fields = ('cliente__nombre_completo', 'id')
    inlines = [DetalleCotizacionInline]

class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 1

@admin.register(OrdenVenta)
class OrdenVentaAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'vendedor', 'sucursal', 'total', 'estado', 'fecha_venta')
    list_filter = ('estado', 'sucursal', 'fecha_venta')
    search_fields = ('cliente__nombre_completo', 'id')
    inlines = [DetalleVentaInline]

class RepuestoUtilizadoInline(admin.TabularInline):
    model = RepuestoUtilizado
    extra = 1

@admin.register(OrdenTrabajo)
class OrdenTrabajoAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'vehiculo_info', 'mecanico_asignado', 'sucursal', 'total_servicio', 'estado', 'fecha_ingreso')
    list_filter = ('estado', 'sucursal', 'mecanico_asignado')
    search_fields = ('cliente__nombre_completo', 'vehiculo_info', 'id')
    inlines = [RepuestoUtilizadoInline]

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'tipo', 'sucursal', 'precio', 'cantidad')
    list_filter = ('tipo', 'sucursal')
    search_fields = ('nombre',)

@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'tipo', 'monto', 'descripcion', 'sucursal', 'creado_por')
    list_filter = ('tipo', 'sucursal', 'fecha')
    search_fields = ('descripcion',)

# --- Registro de Modelos Simples ---
# Estos modelos no necesitan una personalización compleja y se registran directamente.

admin.site.register(Sucursal)
admin.site.register(Cliente)
