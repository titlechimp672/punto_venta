from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class StockProducto(models.Model):
    """
    Stock actual de cada producto en el negocio
    Se relaciona con ProductoNegocio (no directamente con ProductoMaestro)
    """
    # Relación principal
    producto_negocio = models.OneToOneField('ventas.ProductoNegocio', on_delete=models.CASCADE,
                                          related_name='stock')
    
    # Cantidades
    cantidad_actual = models.DecimalField(max_digits=10, decimal_places=2, default=0,
                                        validators=[MinValueValidator(Decimal('0.00'))],
                                        help_text="Cantidad actual en stock")
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=2, default=0,
                                     validators=[MinValueValidator(Decimal('0.00'))],
                                     help_text="Cantidad mínima antes de alerta")
    stock_maximo = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                     validators=[MinValueValidator(Decimal('0.00'))],
                                     help_text="Cantidad máxima recomendada")
    
    # Ubicación en el almacén/tienda
    ubicacion = models.CharField(max_length=100, null=True, blank=True,
                               help_text="Ubicación física del producto (ej: Pasillo 1, Estante A)")
    
    # Control de fechas para productos perecederos
    fecha_ultimo_ingreso = models.DateTimeField(null=True, blank=True)
    fecha_vencimiento_proximo = models.DateField(null=True, blank=True,
                                                help_text="Fecha de vencimiento del lote más próximo a vencer")
    
    # Control y auditoría
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Stock de Producto"
        verbose_name_plural = "Stock de Productos"
        ordering = ['producto_negocio']
        indexes = [
            models.Index(fields=['producto_negocio', 'cantidad_actual']),
            models.Index(fields=['stock_minimo']),
        ]
    
    def __str__(self):
        return f"{self.producto_negocio}: {self.cantidad_actual} unidades"
    
    @property
    def en_stock_minimo(self):
        """Retorna True si está en el límite de stock mínimo"""
        return self.cantidad_actual <= self.stock_minimo
    
    @property
    def sin_stock(self):
        """Retorna True si no hay stock"""
        return self.cantidad_actual <= 0
    
    @property
    def nivel_stock(self):
        """Retorna el nivel de stock: alto, medio, bajo, agotado"""
        if self.cantidad_actual <= 0:
            return 'agotado'
        elif self.cantidad_actual <= self.stock_minimo:
            return 'bajo'
        elif self.stock_maximo and self.cantidad_actual >= self.stock_maximo * 0.8:
            return 'alto'
        else:
            return 'medio'


class MovimientoInventario(models.Model):
    """
    Registro de todos los movimientos de inventario (entradas, salidas, ajustes)
    """
    TIPOS_MOVIMIENTO = [
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
        ('ajuste_positivo', 'Ajuste Positivo'),
        ('ajuste_negativo', 'Ajuste Negativo'),
        ('venta', 'Venta'),
        ('devolucion', 'Devolución'),
        ('merma', 'Merma'),
        ('traslado', 'Traslado'),
    ]
    
    MOTIVOS = [
        ('compra', 'Compra a Proveedor'),
        ('venta', 'Venta a Cliente'),
        ('ajuste_inventario', 'Ajuste de Inventario'),
        ('producto_vencido', 'Producto Vencido'),
        ('producto_dañado', 'Producto Dañado'),
        ('devolucion_cliente', 'Devolución de Cliente'),
        ('devolucion_proveedor', 'Devolución a Proveedor'),
        ('traslado_interno', 'Traslado Interno'),
        ('inicial', 'Inventario Inicial'),
        ('otro', 'Otro'),
    ]
    
    # Relaciones
    stock_producto = models.ForeignKey(StockProducto, on_delete=models.CASCADE,
                                     related_name='movimientos')
    
    # Información del movimiento
    tipo = models.CharField(max_length=20, choices=TIPOS_MOVIMIENTO)
    motivo = models.CharField(max_length=25, choices=MOTIVOS)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2,
                                 help_text="Cantidad (positiva para entradas, negativa para salidas)")
    cantidad_anterior = models.DecimalField(max_digits=10, decimal_places=2,
                                          help_text="Stock antes del movimiento")
    cantidad_nueva = models.DecimalField(max_digits=10, decimal_places=2,
                                       help_text="Stock después del movimiento")
    
    # Información adicional
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                       help_text="Costo unitario del producto en este movimiento")
    lote = models.CharField(max_length=50, null=True, blank=True,
                          help_text="Número de lote (para productos con lotes)")
    fecha_vencimiento = models.DateField(null=True, blank=True,
                                       help_text="Fecha de vencimiento del lote")
    
    # Referencias
    venta_relacionada = models.ForeignKey('ventas.Venta', on_delete=models.SET_NULL,
                                        null=True, blank=True,
                                        help_text="Venta que generó este movimiento")
    documento_referencia = models.CharField(max_length=100, null=True, blank=True,
                                          help_text="Número de factura, remisión, etc.")
    
    # Control y auditoría
    fecha_movimiento = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(User, on_delete=models.PROTECT,
                              help_text="Usuario que realizó el movimiento")
    notas = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Movimiento de Inventario"
        verbose_name_plural = "Movimientos de Inventario"
        ordering = ['-fecha_movimiento']
        indexes = [
            models.Index(fields=['stock_producto', '-fecha_movimiento']),
            models.Index(fields=['tipo', '-fecha_movimiento']),
            models.Index(fields=['usuario', '-fecha_movimiento']),
        ]
    
    def __str__(self):
        signo = '+' if self.cantidad >= 0 else ''
        return f"{self.stock_producto.producto_negocio.producto_maestro.nombre_comercial}: {signo}{self.cantidad} ({self.get_tipo_display()})"


class AlertaInventario(models.Model):
    """
    Sistema de alertas para stock bajo, productos vencidos, etc.
    """
    TIPOS_ALERTA = [
        ('stock_bajo', 'Stock Bajo'),
        ('sin_stock', 'Sin Stock'),
        ('producto_vencido', 'Producto Vencido'),
        ('proximo_vencer', 'Próximo a Vencer'),
        ('stock_alto', 'Stock Alto'),
        ('venta_emergencia', 'Venta de Emergencia'),
    ]
    
    PRIORIDADES = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('critica', 'Crítica'),
    ]
    
    # Relaciones
    stock_producto = models.ForeignKey(StockProducto, on_delete=models.CASCADE,
                                     related_name='alertas')
    
    # Información de la alerta
    tipo = models.CharField(max_length=20, choices=TIPOS_ALERTA)
    prioridad = models.CharField(max_length=10, choices=PRIORIDADES)
    mensaje = models.TextField(help_text="Mensaje descriptivo de la alerta")
    
    # Control
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)
    resuelto_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='alertas_resueltas')
    notas_resolucion = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Alerta de Inventario"
        verbose_name_plural = "Alertas de Inventario"
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['stock_producto', 'activa', '-fecha_creacion']),
            models.Index(fields=['tipo', 'prioridad']),
        ]
    
    def __str__(self):
        return f"{self.get_tipo_display()}: {self.stock_producto.producto_negocio.producto_maestro.nombre_comercial}"
    
    def resolver(self, usuario, notas=''):
        """Marca la alerta como resuelta"""
        from django.utils import timezone
        self.activa = False
        self.fecha_resolucion = timezone.now()
        self.resuelto_por = usuario
        self.notas_resolucion = notas
        self.save()


class InventarioFisico(models.Model):
    """
    Registro de inventarios físicos (conteos) realizados en el negocio
    """
    ESTADOS = [
        ('planificado', 'Planificado'),
        ('en_proceso', 'En Proceso'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    ]
    
    # Información general
    negocio = models.ForeignKey('nucleo.Negocio', on_delete=models.CASCADE,
                              related_name='inventarios_fisicos')
    nombre = models.CharField(max_length=200, help_text="Nombre del inventario físico")
    descripcion = models.TextField(null=True, blank=True)
    
    # Fechas
    fecha_planificada = models.DateTimeField(help_text="Fecha planificada para el inventario")
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_finalizacion = models.DateTimeField(null=True, blank=True)
    
    # Control
    estado = models.CharField(max_length=15, choices=ESTADOS, default='planificado')
    creado_por = models.ForeignKey(User, on_delete=models.PROTECT,
                                 related_name='inventarios_creados')
    
    class Meta:
        verbose_name = "Inventario Físico"
        verbose_name_plural = "Inventarios Físicos"
        ordering = ['-fecha_planificada']
    
    def __str__(self):
        return f"{self.nombre} - {self.negocio.nombre} ({self.get_estado_display()})"


class DetalleInventarioFisico(models.Model):
    """
    Detalle del conteo físico por producto
    """
    inventario_fisico = models.ForeignKey(InventarioFisico, on_delete=models.CASCADE,
                                        related_name='detalles')
    stock_producto = models.ForeignKey(StockProducto, on_delete=models.CASCADE)
    
    # Cantidades
    cantidad_sistema = models.DecimalField(max_digits=10, decimal_places=2,
                                         help_text="Cantidad según el sistema")
    cantidad_contada = models.DecimalField(max_digits=10, decimal_places=2,
                                         help_text="Cantidad contada físicamente")
    diferencia = models.DecimalField(max_digits=10, decimal_places=2,
                                   help_text="Diferencia (contada - sistema)")
    
    # Control
    contado_por = models.ForeignKey(User, on_delete=models.PROTECT,
                                  related_name='conteos_realizados')
    fecha_conteo = models.DateTimeField(auto_now_add=True)
    notas = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Detalle de Inventario Físico"
        verbose_name_plural = "Detalles de Inventario Físico"
        unique_together = ['inventario_fisico', 'stock_producto']
    
    def __str__(self):
        return f"{self.inventario_fisico.nombre}: {self.stock_producto.producto_negocio.producto_maestro.nombre_comercial}"
    
    def save(self, *args, **kwargs):
        # Calcular diferencia automáticamente
        self.diferencia = self.cantidad_contada - self.cantidad_sistema
        super().save(*args, **kwargs)