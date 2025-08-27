from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    # Productos del negocio
    path('negocio/<uuid:negocio_id>/productos/', 
         views.ProductosNegocioListView.as_view(), 
         name='productos_negocio_list'),
    
    path('negocio/<uuid:negocio_id>/productos/<int:producto_id>/editar/', 
         views.EditarProductoNegocioView.as_view(), 
         name='editar_producto_negocio'),
    
    # Catálogo maestro
    path('negocio/<uuid:negocio_id>/catalogo-maestro/', 
         views.CatalogoMaestroView.as_view(), 
         name='catalogo_maestro'),
    
    # AJAX
    path('negocio/<uuid:negocio_id>/agregar-producto/', 
         views.AgregarProductoAjaxView.as_view(), 
         name='agregar_producto_ajax'),
    
    path('negocio/<uuid:negocio_id>/crear-producto-personalizado/', 
         views.CrearProductoPersonalizadoAjaxView.as_view(), 
         name='crear_producto_personalizado'),
    
    path('negocio/<uuid:negocio_id>/buscar-productos/', 
         views.BuscarProductosAjaxView.as_view(), 
         name='buscar_productos_ajax'),
    
    # POS (Punto de Venta)
    path('negocio/<uuid:negocio_id>/pos/', 
         views.POSView.as_view(), 
         name='pos'),
    
    path('negocio/<uuid:negocio_id>/pos/corte-caja/', 
         views.POSCorteCajaView.as_view(), 
         name='pos_corte_caja'),
    
    path('negocio/<uuid:negocio_id>/procesar-venta/', 
         views.ProcesarVentaAjaxView.as_view(), 
         name='procesar_venta_ajax'),
    
    # Inventario
    path('negocio/<uuid:negocio_id>/inventario/', 
         views.InventarioView.as_view(), 
         name='inventario'),
    
    path('negocio/<uuid:negocio_id>/inventario/ajustes/', 
         views.AjustesInventarioView.as_view(), 
         name='ajustes_inventario'),
    
    path('negocio/<uuid:negocio_id>/inventario/reportes/', 
         views.ReportesInventarioView.as_view(), 
         name='reportes_inventario'),
    
    path('negocio/<uuid:negocio_id>/inventario/alertas/', 
         views.AlertasStockView.as_view(), 
         name='alertas_stock'),
    
    path('negocio/<uuid:negocio_id>/inventario/producto/<int:producto_id>/movimientos/', 
         views.MovimientosProductoView.as_view(), 
         name='movimientos_producto'),
    
    # AJAX Inventario
    path('negocio/<uuid:negocio_id>/inventario/ajustar-stock/', 
         views.AjustarStockAjaxView.as_view(), 
         name='ajustar_stock_ajax'),
    
    path('negocio/<uuid:negocio_id>/inventario/contador-alertas/', 
         views.ContadorAlertasAjaxView.as_view(), 
         name='contador_alertas_ajax'),
    
    path('negocio/<uuid:negocio_id>/inventario/resolver-alerta/<int:alerta_id>/', 
         views.ResolverAlertaAjaxView.as_view(), 
         name='resolver_alerta_ajax'),
]