from django.contrib import admin
from .models import CatalogoMaestro, DepartamentoMaestro, CategoriaMaestra, ProductoMaestro, ConfiguracionCatalogo


@admin.register(CatalogoMaestro)
class CatalogoMaestroAdmin(admin.ModelAdmin):
    list_display = ['codigo_catalogo', 'nombre', 'tipo_negocio', 'activo', 'fecha_creacion']
    list_filter = ['tipo_negocio', 'activo']
    search_fields = ['nombre', 'codigo_catalogo']
    ordering = ['codigo_catalogo']


@admin.register(DepartamentoMaestro)
class DepartamentoMaestroAdmin(admin.ModelAdmin):
    list_display = ['codigo_departamento', 'nombre', 'catalogo_maestro', 'orden', 'activo']
    list_filter = ['catalogo_maestro', 'activo']
    search_fields = ['nombre', 'codigo_departamento']
    ordering = ['catalogo_maestro', 'orden']


@admin.register(CategoriaMaestra)
class CategoriaMaestraAdmin(admin.ModelAdmin):
    list_display = ['codigo_categoria', 'nombre', 'departamento_maestro', 'orden', 'activo']
    list_filter = ['departamento_maestro__catalogo_maestro', 'activo']
    search_fields = ['nombre', 'codigo_categoria']
    ordering = ['departamento_maestro', 'orden']


@admin.register(ProductoMaestro)
class ProductoMaestroAdmin(admin.ModelAdmin):
    list_display = ['codigo_global', 'nombre_comercial', 'marca', 'categoria_maestra', 'activo']
    list_filter = ['categoria_maestra__departamento_maestro__catalogo_maestro', 'marca', 'activo', 'es_perecedero']
    search_fields = ['codigo_global', 'nombre_comercial', 'marca', 'codigo_barras']
    ordering = ['categoria_maestra', 'nombre_comercial']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']


@admin.register(ConfiguracionCatalogo)
class ConfiguracionCatalogoAdmin(admin.ModelAdmin):
    list_display = ['negocio', 'catalogos_display', 'fecha_configuracion']
    filter_horizontal = ['catalogos_activos']
    search_fields = ['negocio__nombre']
    
    def catalogos_display(self, obj):
        return ", ".join([cat.codigo_catalogo for cat in obj.catalogos_activos.all()])
    catalogos_display.short_description = 'Catálogos Activos'