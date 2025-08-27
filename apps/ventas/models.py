from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal, ROUND_HALF_UP
import uuid


class ProductoNegocio(models.Model):
    """
    Configuración LOCAL del producto por negocio
    Conecta ProductoMaestro (global) con precios y configuración específica del negocio
    """
    # Relaciones
    negocio = models.ForeignKey('nucleo.Negocio', on_delete=models.CASCADE, 
                              related_name='productos_negocio')
    producto_maestro = models.ForeignKey('productos.ProductoMaestro', on_delete=models.CASCADE,
                                       related_name='configuraciones_negocio')
    
    # Códigos locales (opcionales - el negocio puede usar sus propios códigos)
    sku_local = models.CharField(max_length=50, null=True, blank=True,
                               help_text="SKU interno del negocio (opcional)")
    codigo_interno = models.CharField(max_length=50, null=True, blank=True,
                                    help_text="Código interno del negocio (opcional)")
    
    # PRECIOS - Responsabilidad del CLIENTE
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2,
                                      validators=[MinValueValidator(Decimal('0.00'))],
                                      help_text="Precio al que el negocio compra el producto")
    precio_venta = models.DecimalField(max_digits=10, decimal_places=2,
                                     validators=[MinValueValidator(Decimal('0.01'))],
                                     help_text="Precio al que el negocio vende el producto")
    margen_ganancia = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True,
                                        help_text="Calculado automáticamente")
    
    # Precios adicionales
    precio_mayoreo = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                       validators=[MinValueValidator(Decimal('0.01'))],
                                       help_text="Precio de mayoreo (opcional)")
    cantidad_mayoreo = models.PositiveIntegerField(default=12,
                                                 help_text="Cantidad mínima para precio de mayoreo")
    
    # Configuración del producto en el negocio
    activo_en_negocio = models.BooleanField(default=True,
                                          help_text="Si el producto está activo en este negocio")
    visible_en_pos = models.BooleanField(default=True,
                                       help_text="Si aparece en el POS")
    
    # Configuración de IVA local (puede ser diferente al maestro)
    aplica_iva_local = models.BooleanField(null=True, blank=True,
                                         help_text="Si no se especifica, usa el del producto maestro")
    iva_porcentaje_local = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                             validators=[MinValueValidator(Decimal('0.00')), 
                                                       MaxValueValidator(Decimal('100.00'))],
                                             help_text="Si no se especifica, usa el del producto maestro")
    
    # INVENTARIO
    stock_actual = models.DecimalField(max_digits=10, decimal_places=2, default=0,
                                     validators=[MinValueValidator(Decimal('0.00'))],
                                     help_text="Stock actual del producto")
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=2, default=5,
                                     validators=[MinValueValidator(Decimal('0.00'))],
                                     help_text="Stock mínimo para generar alerta")
    stock_maximo = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                     validators=[MinValueValidator(Decimal('0.00'))],
                                     help_text="Stock máximo recomendado")
    
    # Control de inventario
    maneja_inventario = models.BooleanField(default=True,
                                          help_text="Si el producto maneja control de inventario")
    permite_venta_sin_stock = models.BooleanField(default=False,
                                                help_text="Permite vender aunque no haya stock")
    
    # Notas y configuración adicional
    notas_negocio = models.TextField(null=True, blank=True,
                                   help_text="Notas específicas del negocio sobre este producto")
    
    # Control y auditoría
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    agregado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='productos_agregados')
    
    class Meta:
        verbose_name = "Producto del Negocio"
        verbose_name_plural = "Productos del Negocio"
        unique_together = ['negocio', 'producto_maestro']
        ordering = ['producto_maestro__categoria_maestra', 'producto_maestro__nombre_comercial']
        indexes = [
            models.Index(fields=['negocio', 'activo_en_negocio', 'visible_en_pos']),
            models.Index(fields=['sku_local']),
            models.Index(fields=['codigo_interno']),
        ]
    
    def __str__(self):
        return f"{self.negocio.nombre}: {self.producto_maestro.nombre_comercial}"
    
    def save(self, *args, **kwargs):
        # Calcular margen de ganancia automáticamente
        if self.precio_compra and self.precio_venta and self.precio_compra > 0:
            ganancia = self.precio_venta - self.precio_compra
            margen_calculado = (ganancia / self.precio_compra) * 100
            self.margen_ganancia = min(margen_calculado.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), 
                                     Decimal('999999.99'))
        else:
            self.margen_ganancia = Decimal('0.00')
        
        # Validar antes de guardar
        self.full_clean()
        super().save(*args, **kwargs)
    
    def clean(self):
        """Validaciones del modelo"""
        if self.precio_venta and self.precio_compra:
            if self.precio_venta < self.precio_compra:
                raise ValidationError({
                    'precio_venta': 'El precio de venta debe ser mayor al precio de compra para generar ganancias'
                })
        
        # Solo validar mayoreo si realmente se configuró un precio
        if self.precio_mayoreo is not None and self.precio_mayoreo > 0:
            if self.precio_venta and self.precio_mayoreo >= self.precio_venta:
                raise ValidationError(
                    'El precio de mayoreo debe ser menor al precio regular para ofrecer un descuento por volumen. '
                    'Si no deseas ofrecer precios de mayoreo, puedes dejar este campo vacío.'
                )
    
    @property
    def aplica_iva(self):
        """Retorna si aplica IVA (local o del maestro)"""
        if self.aplica_iva_local is not None:
            return self.aplica_iva_local
        return self.producto_maestro.aplica_iva
    
    @property
    def iva_porcentaje(self):
        """Retorna el porcentaje de IVA (local o del maestro)"""
        if self.iva_porcentaje_local is not None:
            return self.iva_porcentaje_local
        return self.producto_maestro.iva_porcentaje
    
    @property
    def precio_con_iva(self):
        """Retorna el precio de venta con IVA incluido"""
        if self.aplica_iva:
            return self.precio_venta * (1 + self.iva_porcentaje / 100)
        return self.precio_venta
    
    @property
    def ganancia_neta(self):
        """Retorna la ganancia neta por producto"""
        return self.precio_venta - self.precio_compra
    
    @property
    def stock_bajo(self):
        """Retorna True si el stock está por debajo del mínimo"""
        return self.maneja_inventario and self.stock_actual <= self.stock_minimo
    
    @property
    def stock_agotado(self):
        """Retorna True si no hay stock"""
        return self.maneja_inventario and self.stock_actual <= 0
    
    @property
    def disponible_para_venta(self):
        """Retorna True si el producto puede venderse"""
        if not self.activo_en_negocio or not self.visible_en_pos:
            return False
        if not self.maneja_inventario:
            return True
        return self.stock_actual > 0 or self.permite_venta_sin_stock
    
    @property
    def cantidad_reposicion(self):
        """Retorna la cantidad necesaria para alcanzar el stock mínimo"""
        if not self.maneja_inventario:
            return 0
        if self.stock_actual >= self.stock_minimo:
            return 0
        return self.stock_minimo - self.stock_actual
    
    @property
    def porcentaje_stock(self):
        """Retorna el porcentaje de stock actual respecto al mínimo"""
        if not self.maneja_inventario or self.stock_minimo == 0:
            return 100
        return (self.stock_actual / self.stock_minimo) * 100
    
    @property
    def es_critico(self):
        """Retorna True si el stock es crítico (menos del 50% del mínimo)"""
        return self.porcentaje_stock < 50
    
    @property
    def valor_stock(self):
        """Retorna el valor del stock actual basado en el precio de venta"""
        if not self.maneja_inventario:
            return 0
        return self.stock_actual * self.precio_venta
    
    def ajustar_stock(self, cantidad, tipo_movimiento='venta', motivo='', usuario=None):
        """Ajusta el stock del producto"""
        
        if not self.maneja_inventario:
            return False
            
        # Asegurar que cantidad sea Decimal para evitar errores de tipo
        from decimal import Decimal
        if not isinstance(cantidad, Decimal):
            cantidad = Decimal(str(cantidad))
        
        # Calcular nuevo stock según el tipo de movimiento
        if tipo_movimiento == 'venta':
            nuevo_stock = self.stock_actual - abs(cantidad)
        elif tipo_movimiento == 'merma':
            nuevo_stock = self.stock_actual - abs(cantidad)
        elif tipo_movimiento == 'ajuste':
            # AJUSTE: Establecer el stock al valor indicado (no sumar ni restar)
            nuevo_stock = cantidad
        else:  # entrada, devolucion
            # Para estos tipos, se suma al stock actual
            nuevo_stock = self.stock_actual + cantidad
            
        
        if nuevo_stock < 0 and not self.permite_venta_sin_stock:
            return False
            
        # Crear registro del movimiento de inventario
        if usuario:
            
            # Para ajustes, calcular la diferencia real
            if tipo_movimiento == 'ajuste':
                cantidad_movimiento = nuevo_stock - self.stock_actual
            else:
                cantidad_movimiento = cantidad
            
            movimiento = MovimientoInventario.objects.create(
                producto_negocio=self,
                usuario=usuario,
                tipo_movimiento=tipo_movimiento,
                cantidad=cantidad_movimiento,
                stock_anterior=self.stock_actual,
                stock_nuevo=max(nuevo_stock, Decimal('0')),
                motivo=motivo
            )
        
        # Actualizar stock actual (asegurar que no sea negativo)
        stock_anterior = self.stock_actual
        self.stock_actual = max(nuevo_stock, Decimal('0'))
        
        self.save(update_fields=['stock_actual'])
        
        # 🔧 SINCRONIZAR: Actualizar también el stock en StockProducto si existe
        try:
            from apps.inventario.models import StockProducto
            stock_producto = StockProducto.objects.get(producto_negocio=self)
            stock_anterior_sp = stock_producto.cantidad_actual
            stock_producto.cantidad_actual = self.stock_actual
            stock_producto.save(update_fields=['cantidad_actual'])
        except StockProducto.DoesNotExist:
            # Si no existe StockProducto, crearlo
            new_stock_producto = StockProducto.objects.create(
                producto_negocio=self,
                cantidad_actual=self.stock_actual,
                stock_minimo=self.stock_minimo
            )
        except Exception as sync_error:
            pass
        
        return True


class MovimientoInventario(models.Model):
    """Registro de movimientos de inventario"""
    TIPOS_MOVIMIENTO = [
        ('entrada', 'Entrada de Mercancía'),
        ('venta', 'Venta'),
        ('ajuste', 'Ajuste de Inventario'),
        ('devolucion', 'Devolución'),
        ('merma', 'Merma'),
        ('traspaso', 'Traspaso'),
    ]
    
    # Relaciones
    producto_negocio = models.ForeignKey(ProductoNegocio, on_delete=models.CASCADE, 
                                       related_name='movimientos_inventario')
    usuario = models.ForeignKey(User, on_delete=models.PROTECT, 
                              related_name='movimientos_inventario')
    
    # Datos del movimiento
    fecha = models.DateTimeField(auto_now_add=True)
    tipo_movimiento = models.CharField(max_length=15, choices=TIPOS_MOVIMIENTO)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    stock_anterior = models.DecimalField(max_digits=10, decimal_places=2)
    stock_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Información adicional
    motivo = models.CharField(max_length=200, null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    documento_referencia = models.CharField(max_length=100, null=True, blank=True,
                                          help_text="Factura, remisión, etc.")
    
    # Relación con venta (si aplica)
    venta = models.ForeignKey('Venta', on_delete=models.SET_NULL, 
                            null=True, blank=True, related_name='movimientos_inventario')
    
    class Meta:
        verbose_name = "Movimiento de Inventario"
        verbose_name_plural = "Movimientos de Inventario"
        ordering = ['-fecha']
        indexes = [
            models.Index(fields=['producto_negocio', '-fecha']),
            models.Index(fields=['tipo_movimiento', '-fecha']),
            models.Index(fields=['usuario', '-fecha']),
        ]
    
    def __str__(self):
        return f"{self.get_tipo_movimiento_display()}: {self.producto_negocio.producto_maestro.nombre_comercial} ({self.cantidad})"


class Venta(models.Model):
    """Registro de venta realizada en el negocio"""
    METODOS_PAGO = [
        ('efectivo', 'Efectivo'),
        ('tarjeta_debito', 'Tarjeta de Débito'),
        ('tarjeta_credito', 'Tarjeta de Crédito'),
        ('transferencia', 'Transferencia'),
        ('credito', 'Crédito (Fiado)'),
        ('mixto', 'Pago Mixto'),
    ]
    
    ESTADOS_VENTA = [
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('pendiente', 'Pendiente'),
    ]
    
    # Relaciones
    negocio = models.ForeignKey('nucleo.Negocio', on_delete=models.CASCADE, related_name='ventas')
    cajero = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ventas_realizadas')
    cliente = models.ForeignKey('nucleo.Cliente', on_delete=models.SET_NULL, 
                              null=True, blank=True, related_name='compras')
    
    # Información de la venta
    folio = models.CharField(max_length=20, unique=True, editable=False)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    fecha = models.DateTimeField(auto_now_add=True)
    
    # Montos
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    iva_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Método de pago
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    referencia_pago = models.CharField(max_length=100, null=True, blank=True,
                                     help_text="Número de autorización, referencia, etc.")
    dinero_recibido = models.DecimalField(max_digits=10, decimal_places=2, default=0,
                                        help_text="Dinero recibido en efectivo")
    cambio = models.DecimalField(max_digits=10, decimal_places=2, default=0,
                               help_text="Cambio entregado al cliente")
    
    # Control
    estado = models.CharField(max_length=15, choices=ESTADOS_VENTA, default='completada')
    fecha_cancelacion = models.DateTimeField(null=True, blank=True)
    motivo_cancelacion = models.TextField(null=True, blank=True)
    notas = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Venta"
        verbose_name_plural = "Ventas"
        ordering = ['-fecha']
        indexes = [
            models.Index(fields=['negocio', '-fecha']),
            models.Index(fields=['folio']),
            models.Index(fields=['estado', '-fecha']),
            models.Index(fields=['cajero', '-fecha']),
        ]
    
    def __str__(self):
        return f"{self.folio} - ${self.total} ({self.fecha.strftime('%d/%m/%Y %H:%M')})"
    
    def save(self, *args, **kwargs):
        if not self.folio:
            # Generar folio automático
            ultimo_folio = Venta.objects.filter(negocio=self.negocio).aggregate(
                models.Max('id'))['id__max'] or 0
            self.folio = f"{self.negocio.id:03d}-{ultimo_folio + 1:06d}"
        super().save(*args, **kwargs)


class DetalleVenta(models.Model):
    """Detalle de productos vendidos"""
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto_negocio = models.ForeignKey(ProductoNegocio, on_delete=models.CASCADE)
    
    # Cantidades y precios al momento de la venta
    cantidad = models.DecimalField(max_digits=8, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2,
                                        help_text="Precio al momento de la venta")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    descuento_linea = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    iva_linea = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_linea = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Información adicional
    es_mayoreo = models.BooleanField(default=False,
                                   help_text="Si se aplicó precio de mayoreo")
    notas = models.TextField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Detalle de Venta"
        verbose_name_plural = "Detalles de Venta"
        ordering = ['id']
    
    def __str__(self):
        return f"{self.venta.folio}: {self.cantidad} x {self.producto_negocio.producto_maestro.nombre_comercial}"
    
    def save(self, *args, **kwargs):
        # Calcular totales automáticamente
        self.subtotal = self.cantidad * self.precio_unitario
        self.total_linea = self.subtotal - self.descuento_linea + self.iva_linea
        super().save(*args, **kwargs)