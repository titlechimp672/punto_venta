from django.contrib import admin
from .models import StockProducto, MovimientoInventario, AlertaInventario, InventarioFisico, DetalleInventarioFisico


@admin.register(StockProducto)
class StockProductoAdmin(admin.ModelAdmin):
    list_display = ['producto_negocio', 'cantidad_actual', 'stock_minimo', 'nivel_stock', 'ubicacion']
    list_filter = ['producto_negocio__negocio', 'producto_negocio__producto_maestro__categoria_maestra']
    search_fields = ['producto_negocio__producto_maestro__nombre_comercial', 
                    'producto_negocio__producto_maestro__codigo_global', 'ubicacion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    def nivel_stock(self, obj):
        nivel = obj.nivel_stock
        colors = {
            'agotado': 'red',
            'bajo': 'orange', 
            'medio': 'green',
            'alto': 'blue'
        }
        return f'<span style="color: {colors.get(nivel, "black")};">{nivel.title()}</span>'
    nivel_stock.allow_tags = True
    nivel_stock.short_description = 'Nivel de Stock'


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ['stock_producto', 'tipo', 'cantidad', 'cantidad_nueva', 'motivo', 'fecha_movimiento', 'usuario']
    list_filter = ['tipo', 'motivo', 'fecha_movimiento', 'stock_producto__producto_negocio__negocio']
    search_fields = ['stock_producto__producto_negocio__producto_maestro__nombre_comercial',
                    'documento_referencia', 'lote']
    readonly_fields = ['fecha_movimiento']
    date_hierarchy = 'fecha_movimiento'
    
    fieldsets = (
        ('Producto', {
            'fields': ('stock_producto',)
        }),
        ('Movimiento', {
            'fields': ('tipo', 'motivo', 'cantidad', 'cantidad_anterior', 'cantidad_nueva')
        }),
        ('Información Adicional', {
            'fields': ('costo_unitario', 'lote', 'fecha_vencimiento'),
            'classes': ('collapse',)
        }),
        ('Referencias', {
            'fields': ('venta_relacionada', 'documento_referencia'),
            'classes': ('collapse',)
        }),
        ('Control', {
            'fields': ('fecha_movimiento', 'usuario', 'notas')
        }),
    )


@admin.register(AlertaInventario)
class AlertaInventarioAdmin(admin.ModelAdmin):
    list_display = ['stock_producto', 'tipo', 'prioridad', 'activa', 'fecha_creacion']
    list_filter = ['tipo', 'prioridad', 'activa', 'fecha_creacion', 'stock_producto__producto_negocio__negocio']
    search_fields = ['stock_producto__producto_negocio__producto_maestro__nombre_comercial', 'mensaje']
    readonly_fields = ['fecha_creacion', 'fecha_resolucion']
    actions = ['resolver_alertas']
    
    def resolver_alertas(self, request, queryset):
        count = 0
        for alerta in queryset.filter(activa=True):
            alerta.resolver(request.user, 'Resuelto desde admin')
            count += 1
        self.message_user(request, f'{count} alertas resueltas.')
    resolver_alertas.short_description = 'Resolver alertas seleccionadas'


class DetalleInventarioFisicoInline(admin.TabularInline):
    model = DetalleInventarioFisico
    extra = 0
    readonly_fields = ['diferencia', 'fecha_conteo']


@admin.register(InventarioFisico)
class InventarioFisicoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'negocio', 'estado', 'fecha_planificada', 'fecha_finalizacion']
    list_filter = ['estado', 'negocio', 'fecha_planificada']
    search_fields = ['nombre', 'descripcion']
    readonly_fields = ['fecha_inicio', 'fecha_finalizacion']
    inlines = [DetalleInventarioFisicoInline]
    
    fieldsets = (
        ('Información General', {
            'fields': ('negocio', 'nombre', 'descripcion')
        }),
        ('Fechas', {
            'fields': ('fecha_planificada', 'fecha_inicio', 'fecha_finalizacion')
        }),
        ('Control', {
            'fields': ('estado', 'creado_por')
        }),
    )