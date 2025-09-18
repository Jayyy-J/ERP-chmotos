from django.urls import path
from . import views

# Este es el archivo de URLs para la aplicación 'gestion'
# El nombre 'dashboard' es referenciado en settings.py (LOGIN_REDIRECT_URL)
urlpatterns = [
    # --- Dashboard ---
    path('', views.dashboard, name='dashboard'),

    # --- Inventario ---
    path('inventario/', views.vista_inventario, name='inventario'),
    # Aquí irían las URLs para añadir, editar, ajustar inventario, etc.
    # path('inventario/nuevo/', views.crear_producto, name='crear_producto'),

    # --- Clientes ---
    path('clientes/nuevo/', views.CrearCliente.as_view(), name='crear_cliente'),

    # --- Ventas ---
    path('ventas/cotizaciones/', views.listar_cotizaciones, name='listar_cotizaciones'),
    path('ventas/cotizacion/nueva/', views.crear_cotizacion, name='crear_cotizacion'),
    # Aquí irían las URLs para ver detalles, crear órdenes de venta, etc.
    # path('ventas/ordenes/', views.listar_ordenes_venta, name='listar_ordenes_venta'),

    # --- Taller ---
    path('taller/orden/nueva/', views.crear_orden_trabajo, name='crear_orden_trabajo'),
    # Aquí irían las URLs para listar órdenes de trabajo, ver detalles, asignar mecánicos, etc.
    # path('taller/ordenes/', views.listar_ordenes_trabajo, name='listar_ordenes_trabajo'),

    # --- Contabilidad ---
    path('contabilidad/', views.vista_contabilidad, name='contabilidad'),
    path('contabilidad/facturar/<str:tipo>/<int:orden_id>/', views.facturar_orden, name='facturar_orden'),
    # Aquí irían las URLs para registrar gastos, ver reportes financieros, etc.

    # --- Reportes ---
    path('reportes/', views.vista_reportes, name='reportes'),
]
