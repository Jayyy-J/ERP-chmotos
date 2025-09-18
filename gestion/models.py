from django.db import models
from django.conf import settings

# --- Modelos Fundamentales ---

class Sucursal(models.Model):
    """Representa una sucursal o local del concesionario."""
    nombre = models.CharField(max_length=100, verbose_name="Nombre de la Sucursal")
    codigo = models.CharField(max_length=10, unique=True, verbose_name="Código Único")
    direccion = models.TextField(verbose_name="Dirección")

    class Meta:
        verbose_name = "Sucursal"
        verbose_name_plural = "Sucursales"

    def __str__(self):
        return self.nombre

class Cliente(models.Model):
    """Representa a un cliente del concesionario."""
    nombre_completo = models.CharField(max_length=200, verbose_name="Nombre Completo")
    cedula = models.CharField(max_length=20, unique=True, verbose_name="Cédula o Identificación")
    telefono = models.CharField(max_length=20, blank=True, verbose_name="Teléfono")
    email = models.EmailField(blank=True, verbose_name="Correo Electrónico")
    direccion = models.TextField(blank=True, verbose_name="Dirección")

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nombre_completo

class Producto(models.Model):
    """Representa un producto en el inventario, que puede ser una moto o un repuesto."""
    TIPO_CHOICES = [
        ('moto', 'Motocicleta'),
        ('repuesto', 'Repuesto'),
    ]

    nombre = models.CharField(max_length=150, verbose_name="Nombre del Producto")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    cantidad = models.PositiveIntegerField(default=0, verbose_name="Cantidad en Stock")
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE, related_name='productos', verbose_name="Sucursal")
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, verbose_name="Tipo de Producto")

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.nombre} ({self.sucursal.nombre})"

# --- Modelos de Ventas ---

class Cotizacion(models.Model):
    """Representa una cotización de productos para un cliente."""
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobada', 'Aprobada'),
        ('rechazada', 'Rechazada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name="Cliente")
    asesor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="Asesor")
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, verbose_name="Sucursal")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    valida_hasta = models.DateField(verbose_name="Válida Hasta")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Total Cotizado")
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='pendiente', verbose_name="Estado")

    class Meta:
        verbose_name = "Cotización"
        verbose_name_plural = "Cotizaciones"

    def __str__(self):
        return f"Cotización #{self.id} para {self.cliente.nombre_completo}"

class DetalleCotizacion(models.Model):
    """Representa un producto dentro de una cotización."""
    cotizacion = models.ForeignKey(Cotizacion, related_name='detalles', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Unitario")

    class Meta:
        verbose_name = "Detalle de Cotización"
        verbose_name_plural = "Detalles de Cotizaciones"

class OrdenVenta(models.Model):
    """Representa una venta concretada."""
    ESTADO_CHOICES = [
        ('en_proceso', 'En Proceso'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name="Cliente")
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="Vendedor")
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, verbose_name="Sucursal")
    cotizacion = models.OneToOneField(Cotizacion, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Cotización Asociada")
    fecha_venta = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Venta")
    total = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Total de la Venta")
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='en_proceso', verbose_name="Estado")

    class Meta:
        verbose_name = "Orden de Venta"
        verbose_name_plural = "Órdenes de Venta"

    def __str__(self):
        return f"Venta #{self.id} - {self.cliente.nombre_completo}"

class DetalleVenta(models.Model):
    """Representa un producto dentro de una venta."""
    orden_venta = models.ForeignKey(OrdenVenta, related_name='detalles', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, verbose_name="Producto")
    cantidad = models.PositiveIntegerField(default=1, verbose_name="Cantidad")
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Unitario")

    class Meta:
        verbose_name = "Detalle de Venta"
        verbose_name_plural = "Detalles de Ventas"

# --- Modelos de Taller ---

class OrdenTrabajo(models.Model):
    """Representa una orden de servicio en el taller."""
    ESTADO_CHOICES = [
        ('recibido', 'Recibido'),
        ('en_diagnostico', 'En Diagnóstico'),
        ('esperando_repuestos', 'Esperando Repuestos'),
        ('en_reparacion', 'En Reparación'),
        ('completado', 'Completado'),
        ('entregado', 'Entregado'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name="Cliente")
    vehiculo_info = models.CharField(max_length=200, verbose_name="Información del Vehículo (Marca, Modelo, Placa)")
    descripcion_problema = models.TextField(verbose_name="Descripción del Problema")
    mecanico_asignado = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='tareas_asignadas', verbose_name="Mecánico Asignado")
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, verbose_name="Sucursal")
    fecha_ingreso = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Ingreso")
    fecha_finalizacion = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de Finalización")
    repuestos_utilizados = models.ManyToManyField(Producto, through='RepuestoUtilizado', blank=True, verbose_name="Repuestos Utilizados")
    total_servicio = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Total del Servicio")
    estado = models.CharField(max_length=25, choices=ESTADO_CHOICES, default='recibido', verbose_name="Estado")

    class Meta:
        verbose_name = "Orden de Trabajo"
        verbose_name_plural = "Órdenes de Trabajo"

    def __str__(self):
        return f"Orden de Trabajo #{self.id} para {self.cliente.nombre_completo}"

class RepuestoUtilizado(models.Model):
    """Tabla intermedia para registrar los repuestos y su cantidad en una orden de trabajo."""
    orden_trabajo = models.ForeignKey(OrdenTrabajo, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('orden_trabajo', 'producto')
        verbose_name = "Repuesto Utilizado"
        verbose_name_plural = "Repuestos Utilizados"

# --- Modelos de Contabilidad ---

class Transaccion(models.Model):
    """Modelo genérico para registrar cualquier transacción financiera."""
    TIPO_CHOICES = [
        ('ingreso', 'Ingreso'),
        ('gasto', 'Gasto'),
    ]

    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, verbose_name="Sucursal")
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, verbose_name="Tipo de Transacción")
    monto = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Monto")
    descripcion = models.CharField(max_length=255, verbose_name="Descripción")
    fecha = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="Creado por")
    orden_venta = models.ForeignKey(OrdenVenta, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Venta Asociada")
    orden_trabajo = models.ForeignKey(OrdenTrabajo, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Taller Asociado")

    class Meta:
        verbose_name = "Transacción"
        verbose_name_plural = "Transacciones"

    def __str__(self):
        return f"{self.get_tipo_display()} de {self.monto} en {self.sucursal.nombre}"
