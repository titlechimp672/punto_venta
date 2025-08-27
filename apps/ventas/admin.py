from django.contrib import admin
from .models import ProductoNegocio, Venta, DetalleVenta


@admin.register(ProductoNegocio)
class ProductoNegocioAdmin(admin.ModelAdmin):
    list_display = ['producto_maestro', 'negocio', 'precio_compra', 'precio_venta', 'margen_ganancia', 'activo_en_negocio']
    list_filter = ['negocio', 'activo_en_negocio', 'visible_en_pos', 'producto_maestro__categoria_maestra']
    search_fields = ['producto_maestro__nombre_comercial', 'producto_maestro__codigo_global', 'sku_local', 'codigo_interno']
    readonly_fields = ['margen_ganancia', 'fecha_agregado', 'fecha_actualizacion']
    ordering = ['negocio', 'producto_maestro__categoria_maestra']
    
    fieldsets = (
        ('Producto', {
            'fields': ('negocio', 'producto_maestro')
        }),
        ('Códigos Locales', {
            'fields': ('sku_local', 'codigo_interno'),
            'classes': ('collapse',)
        }),
        ('Precios', {
            'fields': ('precio_compra', 'precio_venta', 'margen_ganancia', 'precio_mayoreo', 'cantidad_mayoreo')
        }),
        ('Configuración', {
            'fields': ('activo_en_negocio', 'visible_en_pos')
        }),
        ('IVA Local', {
            'fields': ('aplica_iva_local', 'iva_porcentaje_local'),
            'classes': ('collapse',)
        }),
        ('Información Adicional', {
            'fields': ('notas_negocio', 'agregado_por'),
            'classes': ('collapse',)
        }),
        ('Control', {
            'fields': ('fecha_agregado', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0
    readonly_fields = ['subtotal', 'total_linea']
    fields = ['producto_negocio', 'cantidad', 'precio_unitario', 'subtotal', 'descuento_linea', 'iva_linea', 'total_linea', 'es_mayoreo']


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['folio', 'negocio', 'cajero', 'cliente', 'total', 'metodo_pago', 'estado', 'fecha']
    list_filter = ['negocio', 'estado', 'metodo_pago', 'fecha']
    search_fields = ['folio', 'cliente__nombre', 'cajero__username']
    readonly_fields = ['folio', 'uuid', 'fecha', 'fecha_cancelacion']
    inlines = [DetalleVentaInline]
    date_hierarchy = 'fecha'
    
    fieldsets = (
        ('Información General', {
            'fields': ('folio', 'uuid', 'negocio', 'cajero', 'cliente', 'fecha')
        }),
        ('Montos', {
            'fields': ('subtotal', 'descuento', 'iva_total', 'total')
        }),
        ('Pago', {
            'fields': ('metodo_pago', 'referencia_pago')
        }),
        ('Estado', {
            'fields': ('estado', 'fecha_cancelacion', 'motivo_cancelacion', 'notas')
        }),
    )