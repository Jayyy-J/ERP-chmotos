from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.db import transaction
from django.db.models import Sum, F, Count
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator

from .models import (
    Sucursal, Producto, Cliente, Cotizacion, OrdenVenta, OrdenTrabajo,
    Transaccion, DetalleVenta, DetalleCotizacion
)
from usuarios.models import Empleado
import json # Para la simulación de API

# --- Decorador para comprobación de Roles ---
def rol_requerido(*roles):
    """
    Decorador para restringir el acceso a vistas basado en el rol del usuario.
    Ejemplo de uso: @rol_requerido('Dueño', 'Administrador de Local')
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            if request.user.rol and request.user.rol.nombre in roles:
                return view_func(request, *args, **kwargs)
            else:
                # Opcional: Redirigir a una página de "acceso denegado"
                # return render(request, 'gestion/acceso_denegado.html')
                return HttpResponseForbidden("No tienes permiso para acceder a esta página.")
        return _wrapped_view
    return decorator


# --- Vistas Principales ---

@login_required
def dashboard(request):
    """
    Muestra el dashboard principal. El contenido varía según el rol del usuario.
    """
    user = request.user
    contexto = {'usuario': user}

    if user.rol:
        # Dashboard para el Dueño (vista consolidada)
        if user.rol.nombre == 'Dueño':
            contexto['total_sucursales'] = Sucursal.objects.count()
            contexto['total_ventas'] = OrdenVenta.objects.filter(estado='completada').aggregate(total=Sum('total'))['total'] or 0
            contexto['total_clientes'] = Cliente.objects.count()
            contexto['productos_poco_stock'] = Producto.objects.filter(cantidad__lte=5).count()

            # Datos para gráficos (ejemplo)
            ventas_por_sucursal = OrdenVenta.objects.filter(estado='completada') \
                .values('sucursal__nombre') \
                .annotate(total=Sum('total')) \
                .order_by('sucursal__nombre')
            contexto['ventas_sucursal_labels'] = [v['sucursal__nombre'] for v in ventas_por_sucursal]
            contexto['ventas_sucursal_data'] = [float(v['total']) for v in ventas_por_sucursal]

        # Dashboard para el Administrador de Local
        elif user.rol.nombre == 'Administrador de Local' and user.sucursal:
            sucursal = user.sucursal
            contexto['sucursal'] = sucursal
            contexto['total_ventas_sucursal'] = OrdenVenta.objects.filter(sucursal=sucursal, estado='completada').aggregate(total=Sum('total'))['total'] or 0
            contexto['total_clientes_sucursal'] = OrdenVenta.objects.filter(sucursal=sucursal).values('cliente').distinct().count()
            contexto['ordenes_trabajo_abiertas'] = OrdenTrabajo.objects.filter(sucursal=sucursal).exclude(estado='entregado').count()

        # Dashboard para el Asesor de Ventas
        elif user.rol.nombre == 'Asesor':
            contexto['mis_cotizaciones_pendientes'] = Cotizacion.objects.filter(asesor=user, estado='pendiente').count()
            contexto['mis_ventas_mes'] = OrdenVenta.objects.filter(vendedor=user, estado='completada').count() # Simplificado, se podría filtrar por mes

        # Dashboard para el Mecánico
        elif user.rol.nombre == 'Mecánico':
            contexto['mis_tareas_asignadas'] = OrdenTrabajo.objects.filter(mecanico_asignado=user).exclude(estado__in=['completado', 'entregado']).count()

    return render(request, 'gestion/dashboard.html', contexto)

# --- Módulo de Inventario ---

@login_required
@rol_requerido('Dueño', 'Administrador de Local', 'Almacenista', 'Asesor', 'Mecánico')
def vista_inventario(request):
    """Muestra la lista de productos en el inventario."""
    contexto = {}
    usuario = request.user

    if usuario.rol.nombre == 'Dueño':
        lista_productos = Producto.objects.all().order_by('sucursal', 'nombre')
        contexto['puede_filtrar'] = True
    else:
        lista_productos = Producto.objects.filter(sucursal=usuario.sucursal).order_by('nombre')

    contexto['productos'] = lista_productos
    return render(request, 'gestion/inventario.html', contexto)

from .forms import CotizacionForm, DetalleCotizacionForm, ClienteForm
from django.forms import formset_factory
from decimal import Decimal

# --- Módulo de Clientes ---

@method_decorator(login_required, name='dispatch')
@method_decorator(rol_requerido('Asesor', 'Dueño'), name='dispatch')
class CrearCliente(CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'gestion/crear_cliente.html'
    success_url = reverse_lazy('dashboard') # Redirigir al dashboard o a la lista de clientes

# --- Módulo de Ventas ---

@login_required
@rol_requerido('Asesor')
def listar_cotizaciones(request):
    cotizaciones = Cotizacion.objects.filter(asesor=request.user).order_by('-fecha_creacion')
    return render(request, 'gestion/listar_cotizaciones.html', {'cotizaciones': cotizaciones})


@login_required
@rol_requerido('Asesor')
@transaction.atomic
def crear_cotizacion(request):
    """
    Vista para crear una cotización con múltiples productos.
    """
    DetalleFormSet = formset_factory(DetalleCotizacionForm, extra=1)

    if request.method == 'POST':
        cotizacion_form = CotizacionForm(request.POST)
        detalle_formset = DetalleFormSet(request.POST, prefix='detalles')

        if cotizacion_form.is_valid() and detalle_formset.is_valid():
            # Crear la cotización pero no guardarla aún
            cotizacion = cotizacion_form.save(commit=False)
            cotizacion.asesor = request.user
            cotizacion.sucursal = request.user.sucursal
            cotizacion.total = 0  # Inicializar el total
            cotizacion.save() # Guardar para obtener un ID

            total_cotizacion = Decimal('0.0')
            for form in detalle_formset:
                if form.cleaned_data:
                    detalle = form.save(commit=False)
                    detalle.cotizacion = cotizacion
                    # Asignar precio del producto al momento de la cotización
                    detalle.precio_unitario = detalle.producto.precio
                    detalle.save()
                    total_cotizacion += detalle.producto.precio * detalle.cantidad

            # Actualizar el total de la cotización
            cotizacion.total = total_cotizacion
            cotizacion.save()

            return redirect('listar_cotizaciones')

    else:
        cotizacion_form = CotizacionForm()
        # Limitar productos al stock de la sucursal del usuario
        DetalleFormSet.form.base_fields['producto'].queryset = Producto.objects.filter(sucursal=request.user.sucursal)
        detalle_formset = DetalleFormSet(prefix='detalles')

    contexto = {
        'cotizacion_form': cotizacion_form,
        'detalle_formset': detalle_formset,
        'accion': 'Crear Cotización'
    }
    return render(request, 'gestion/ventas.html', contexto)

# --- Módulo de Taller (Ejemplo de una vista) ---

@login_required
@rol_requerido('Mecánico Jefe')
def crear_orden_trabajo(request):
    # Lógica del formulario para crear una orden de trabajo
    # ...
    return render(request, 'gestion/taller.html', {'accion': 'Crear Orden de Trabajo'})

# --- Módulo de Contabilidad ---

@login_required
@rol_requerido('Contabilidad', 'Dueño')
def vista_contabilidad(request):
    """Muestra un resumen de transacciones."""
    transacciones = Transaccion.objects.all().order_by('-fecha')
    if request.user.rol.nombre != 'Dueño' and request.user.sucursal:
        transacciones = transacciones.filter(sucursal=request.user.sucursal)

    return render(request, 'gestion/contabilidad.html', {'transacciones': transacciones})

def generar_factura_electronica_api(datos_factura):
    """
    FUNCIÓN DE SIMULACIÓN para facturación electrónica.

    Esta función recibe un diccionario con los datos de la factura,
    simula una llamada a un proveedor de facturación electrónica (API externa)
    y devuelve una respuesta.

    Para una implementación real, aquí iría el código que interactúa
    con el servicio de facturación (ej. usando la librería `requests`).

    Args:
        datos_factura (dict): Un diccionario con información como:
            - cliente_nombre
            - cliente_cedula
            - items (lista de dicts con 'producto', 'cantidad', 'precio')
            - total

    Returns:
        dict: Una respuesta simulada en formato JSON.
    """
    print("--- INICIANDO SIMULACIÓN DE FACTURACIÓN ELECTRÓNICA ---")
    print(f"Generando factura para: {datos_factura.get('cliente_nombre')}")
    print(f"Total: {datos_factura.get('total')}")
    print("...Llamando al servicio externo (simulado)...")
    print("...Servicio responde OK...")

    # Simulación de una respuesta exitosa de una API real
    respuesta_simulada = {
        "status": "success",
        "message": "Factura generada y enviada al SRI/DIAN exitosamente.",
        "id_factura": f"FAC-SIMULADA-{json.dumps(datos_para_api['total'])}",
        "xml_url": "https://proveedor.com/facturas/FAC-SIMULADA-123.xml",
        "pdf_url": "https://proveedor.com/facturas/FAC-SIMULADA-123.pdf"
    }

    print("--- SIMULACIÓN FINALIZADA ---")

    return respuesta_simulada

@login_required
@rol_requerido('Contabilidad')
def facturar_orden(request, tipo, orden_id):
    """
    Vista que toma una orden de venta o trabajo, prepara los datos
    y llama a la función de simulación de facturación.
    """
    datos_para_api = {}
    if tipo == 'venta':
        orden = get_object_or_404(OrdenVenta, id=orden_id)
        datos_para_api = {
            "cliente_nombre": orden.cliente.nombre_completo,
            "cliente_cedula": orden.cliente.cedula,
            "items": list(orden.detalles.values('producto__nombre', 'cantidad', 'precio_unitario')),
            "total": orden.total,
        }
    elif tipo == 'taller':
        orden = get_object_or_404(OrdenTrabajo, id=orden_id)
        # Lógica similar para orden de trabajo
        datos_para_api = {
            "cliente_nombre": orden.cliente.nombre_completo,
            # ... otros campos
            "total": orden.total_servicio,
        }

    if datos_para_api:
        # Llamamos a nuestra función de simulación
        resultado_api = generar_factura_electronica_api(datos_para_api)
        # Podríamos guardar el resultado o simplemente mostrarlo
        return JsonResponse(resultado_api)

    return JsonResponse({"status": "error", "message": "Tipo de orden no válida."}, status=400)


# --- Módulo de Reportes ---
@login_required
@rol_requerido('Dueño', 'Administrador de Local')
def vista_reportes(request):
    """Página de reportes (placeholder)."""
    # Aquí iría la lógica para generar reportes más complejos
    return render(request, 'gestion/reportes.html')

# --- Lógica de descuento de inventario (ejemplo) ---
def descontar_inventario_venta(orden_venta_id):
    """
    Descuenta del stock los productos de una orden de venta.
    Debe ejecutarse dentro de una transacción para asegurar atomicidad.
    """
    try:
        with transaction.atomic():
            venta = OrdenVenta.objects.select_for_update().get(id=orden_venta_id)
            if not venta.estado == 'completada':
                return # Solo descontar si la venta está completada

            detalles = venta.detalles.all()
            for detalle in detalles:
                # Usamos select_for_update para bloquear la fila del producto
                producto = Producto.objects.select_for_update().get(id=detalle.producto.id)
                if producto.cantidad < detalle.cantidad:
                    # Si no hay stock suficiente, se podría cancelar la transacción
                    raise ValueError(f"Stock insuficiente para el producto: {producto.nombre}")

                producto.cantidad = F('cantidad') - detalle.cantidad
                producto.save()

            print(f"Inventario descontado para la venta #{venta.id}")

    except Producto.DoesNotExist:
        print("Error: El producto de un detalle no fue encontrado.")
    except Exception as e:
        print(f"Error al descontar inventario: {e}")
