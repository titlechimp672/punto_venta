from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, FormView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import JsonResponse, Http404
from django.db.models import Q, Count, F, Sum
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.nucleo.models import Cliente, Negocio
from apps.nucleo.ratelimit import VentasRateLimit, InventarioRateLimit, BusquedaRateLimit
from apps.nucleo.logging_config import CriticalOperationLogger
from apps.productos.models import CatalogoMaestro, DepartamentoMaestro, CategoriaMaestra, ProductoMaestro
from .models import ProductoNegocio, Venta, DetalleVenta, MovimientoInventario


class ProductosNegocioListView(LoginRequiredMixin, TemplateView):
    """Vista para listar los productos configurados del negocio"""
    template_name = 'ventas/productos_negocio_list.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Filtros
        search = self.request.GET.get('search', '')
        categoria_id = self.request.GET.get('categoria', '')
        estado = self.request.GET.get('estado', 'todos')
        
        # Query base
        productos_queryset = ProductoNegocio.objects.filter(negocio=negocio).select_related(
            'producto_maestro__categoria_maestra__departamento_maestro__catalogo_maestro'
        )
        
        # Aplicar filtros
        if search:
            productos_queryset = productos_queryset.filter(
                Q(producto_maestro__nombre_comercial__icontains=search) |
                Q(producto_maestro__codigo_global__icontains=search) |
                Q(producto_maestro__marca__icontains=search) |
                Q(sku_local__icontains=search)
            )
        
        if categoria_id:
            productos_queryset = productos_queryset.filter(
                producto_maestro__categoria_maestra_id=categoria_id
            )
        
        if estado == 'activos':
            productos_queryset = productos_queryset.filter(activo_en_negocio=True)
        elif estado == 'inactivos':
            productos_queryset = productos_queryset.filter(activo_en_negocio=False)
        elif estado == 'pos':
            productos_queryset = productos_queryset.filter(visible_en_pos=True)
        
        # Paginación
        paginator = Paginator(productos_queryset.order_by(
            'producto_maestro__categoria_maestra__nombre',
            'producto_maestro__nombre_comercial'
        ), 20)
        page = self.request.GET.get('page')
        productos = paginator.get_page(page)
        
        # Categorías para el filtro
        categorias = CategoriaMaestra.objects.filter(
            productos__configuraciones_negocio__negocio=negocio
        ).distinct().order_by('departamento_maestro__nombre', 'nombre')
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'productos': productos,
            'categorias': categorias,
            'search': search,
            'categoria_id': categoria_id,
            'estado': estado,
            'total_productos': productos_queryset.count(),
        })
        
        return context


class CatalogoMaestroView(LoginRequiredMixin, TemplateView):
    """Vista para explorar el catálogo maestro y agregar productos"""
    template_name = 'ventas/catalogo_maestro.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Filtros
        search = self.request.GET.get('search', '')
        catalogo_id = self.request.GET.get('catalogo', '')
        departamento_id = self.request.GET.get('departamento', '')
        categoria_id = self.request.GET.get('categoria', '')
        solo_disponibles = self.request.GET.get('solo_disponibles', '1') == '1'
        
        # Query base
        productos_queryset = ProductoMaestro.objects.filter(activo=True).select_related(
            'categoria_maestra__departamento_maestro__catalogo_maestro'
        )
        
        # Excluir productos ya configurados si se solicita
        if solo_disponibles:
            productos_configurados = ProductoNegocio.objects.filter(
                negocio=negocio
            ).values_list('producto_maestro_id', flat=True)
            productos_queryset = productos_queryset.exclude(id__in=productos_configurados)
        
        # Aplicar filtros
        if search:
            productos_queryset = productos_queryset.filter(
                Q(nombre_comercial__icontains=search) |
                Q(codigo_global__icontains=search) |
                Q(marca__icontains=search) |
                Q(codigo_barras__icontains=search)
            )
        
        if catalogo_id:
            productos_queryset = productos_queryset.filter(
                categoria_maestra__departamento_maestro__catalogo_maestro_id=catalogo_id
            )
        
        if departamento_id:
            productos_queryset = productos_queryset.filter(
                categoria_maestra__departamento_maestro_id=departamento_id
            )
        
        if categoria_id:
            productos_queryset = productos_queryset.filter(
                categoria_maestra_id=categoria_id
            )
        
        # Paginación
        paginator = Paginator(productos_queryset.order_by(
            'categoria_maestra__departamento_maestro__catalogo_maestro__nombre',
            'categoria_maestra__departamento_maestro__nombre',
            'categoria_maestra__nombre',
            'nombre_comercial'
        ), 24)
        page = self.request.GET.get('page')
        productos = paginator.get_page(page)
        
        # Datos para filtros
        catalogos = CatalogoMaestro.objects.filter(activo=True)
        departamentos = DepartamentoMaestro.objects.filter(activo=True)
        categorias = CategoriaMaestra.objects.filter(activo=True)
        
        # Si hay un catálogo seleccionado, filtrar departamentos
        if catalogo_id:
            departamentos = departamentos.filter(catalogo_maestro_id=catalogo_id)
        
        # Si hay un departamento seleccionado, filtrar categorías
        if departamento_id:
            categorias = categorias.filter(departamento_maestro_id=departamento_id)
        
        # Obtener IDs de productos ya configurados para mostrar en la UI
        productos_configurados_ids = list(ProductoNegocio.objects.filter(
            negocio=negocio
        ).values_list('producto_maestro_id', flat=True))
        
        # Obtener el total real de productos en el catálogo maestro
        total_productos_catalogo = ProductoMaestro.objects.filter(activo=True).count()
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'productos': productos,
            'catalogos': catalogos,
            'departamentos': departamentos,
            'categorias': categorias,
            'search': search,
            'catalogo_id': catalogo_id,
            'departamento_id': departamento_id,
            'categoria_id': categoria_id,
            'solo_disponibles': solo_disponibles,
            'total_productos': total_productos_catalogo,  # Total real del catálogo
            'total_disponibles': productos_queryset.count(),  # Total disponibles para configurar
            'productos_configurados_ids': productos_configurados_ids,
        })
        
        return context


class AgregarProductoAjaxView(LoginRequiredMixin, View):
    """Vista AJAX para agregar producto del catálogo maestro al negocio"""
    login_url = reverse_lazy('nucleo:login')
    
    def post(self, request, negocio_id):
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Obtener datos del formulario
            producto_maestro_id = request.POST.get('producto_maestro_id')
            precio_compra = request.POST.get('precio_compra')
            precio_venta = request.POST.get('precio_venta')
            precio_mayoreo = request.POST.get('precio_mayoreo', '') or None
            
            # Convertir valores numéricos con manejo de errores
            try:
                from decimal import Decimal, InvalidOperation
                precio_compra = Decimal(precio_compra) if precio_compra else None
                precio_venta = Decimal(precio_venta) if precio_venta else None
                precio_mayoreo = Decimal(precio_mayoreo) if precio_mayoreo else None
                cantidad_mayoreo = int(request.POST.get('cantidad_mayoreo', 12))
                stock_inicial = float(request.POST.get('stock_inicial', 0))
                stock_minimo = float(request.POST.get('stock_minimo', 0))
            except (ValueError, TypeError, InvalidOperation):
                return JsonResponse({
                    'success': False,
                    'message': 'Error en los valores numéricos. Verifica precios, cantidad de mayoreo, stock inicial y stock mínimo.'
                })
            
            sku_local = request.POST.get('sku_local', '') or None
            
            # Validaciones
            if not producto_maestro_id or precio_compra is None or precio_venta is None:
                return JsonResponse({
                    'success': False,
                    'message': 'Faltan datos requeridos (ID del producto, precio de compra y precio de venta)'
                })
            
            # Verificar que el producto maestro existe
            try:
                producto_maestro = ProductoMaestro.objects.get(id=producto_maestro_id, activo=True)
            except ProductoMaestro.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'message': 'Producto no encontrado en el catálogo maestro'
                })
            
            # Verificar que no esté ya configurado
            if ProductoNegocio.objects.filter(negocio=negocio, producto_maestro=producto_maestro).exists():
                return JsonResponse({
                    'success': False,
                    'message': 'Este producto ya está configurado en tu negocio'
                })
            
            # Crear el producto del negocio
            producto_negocio = ProductoNegocio.objects.create(
                negocio=negocio,
                producto_maestro=producto_maestro,
                precio_compra=precio_compra,
                precio_venta=precio_venta,
                precio_mayoreo=precio_mayoreo,
                cantidad_mayoreo=cantidad_mayoreo,
                sku_local=sku_local,
                stock_actual=stock_inicial,  # 🔧 CORRECCIÓN: Establecer stock_actual en ProductoNegocio
                stock_minimo=stock_minimo,   # 🔧 CORRECCIÓN: Establecer stock_minimo en ProductoNegocio
                agregado_por=request.user
            )
            
            # Crear registro de stock (siempre necesario para el POS)
            try:
                stock = StockProducto.objects.create(
                    producto_negocio=producto_negocio,
                    cantidad_actual=stock_inicial,
                    stock_minimo=stock_minimo
                )
                
                # Registrar movimiento inicial solo si hay stock
                if stock_inicial > 0:
                    MovimientoInventario.objects.create(
                        stock_producto=stock,
                        tipo='entrada',
                        motivo='inicial',
                        cantidad=stock_inicial,
                        cantidad_anterior=0,
                        cantidad_nueva=stock_inicial,
                        usuario=request.user,
                        notas='Stock inicial al configurar producto'
                    )
            except Exception as stock_error:
                # Si falla la creación de stock completa, intentar crear registro básico pero con el stock inicial
                try:
                    StockProducto.objects.create(
                        producto_negocio=producto_negocio,
                        cantidad_actual=stock_inicial,  # Usar stock_inicial en lugar de 0
                        stock_minimo=max(stock_minimo, 0)  # Ensure it's not negative
                    )
                    print(f"Warning: Failed to create full stock record with movement, but created basic stock: {stock_error}")
                except Exception as fallback_error:
                    print(f"Critical: Failed to create any stock record: {fallback_error}")
                    # Continue anyway, the product is created even if stock fails
            
            # 🔧 SINCRONIZACIÓN: Asegurar que ambos stocks estén alineados
            try:
                if hasattr(producto_negocio, 'stock') and producto_negocio.stock.cantidad_actual != producto_negocio.stock_actual:
                    producto_negocio.stock.cantidad_actual = producto_negocio.stock_actual
                    producto_negocio.stock.save(update_fields=['cantidad_actual'])
            except:
                pass  # Si no hay stock asociado, no hacer nada
            
            return JsonResponse({
                'success': True,
                'message': f'Producto "{producto_maestro.nombre_comercial}" agregado exitosamente',
                'producto_id': producto_negocio.id
            })
            
        except ValidationError as e:
            # Extraer mensajes de error del ValidationError
            if hasattr(e, 'message_dict'):
                # Si hay múltiples errores por campo
                error_messages = []
                for field, messages in e.message_dict.items():
                    for message in messages:
                        error_messages.append(message)
                message = ' '.join(error_messages)
            else:
                # Si es un mensaje simple
                message = str(e)
            
            return JsonResponse({
                'success': False,
                'message': message
            })
        except Exception as e:
            # Error genérico - Log para debugging
            import traceback
            print(f"Error al agregar producto: {str(e)}")
            print(traceback.format_exc())
            
            return JsonResponse({
                'success': False,
                'message': 'Ocurrió un error al agregar el producto. Por favor verifica los datos e intenta nuevamente.'
            })


class EditarProductoNegocioView(LoginRequiredMixin, TemplateView):
    """Vista para editar la configuración de un producto del negocio"""
    template_name = 'ventas/editar_producto_negocio.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        producto_id = self.kwargs.get('producto_id')
        
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        producto_negocio = get_object_or_404(ProductoNegocio, id=producto_id, negocio=negocio)
        
        # El stock ahora está directamente en ProductoNegocio
        stock = None  # Mantenemos compatibilidad con la plantilla
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'producto_negocio': producto_negocio,
            'stock': stock,
        })
        
        return context
    
    def post(self, request, negocio_id, producto_id):
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            producto_negocio = get_object_or_404(ProductoNegocio, id=producto_id, negocio=negocio)
            
            # Actualizar datos del producto
            producto_negocio.precio_compra = request.POST.get('precio_compra')
            producto_negocio.precio_venta = request.POST.get('precio_venta')
            producto_negocio.precio_mayoreo = request.POST.get('precio_mayoreo') or None
            producto_negocio.cantidad_mayoreo = request.POST.get('cantidad_mayoreo', 12)
            producto_negocio.sku_local = request.POST.get('sku_local') or None
            producto_negocio.activo_en_negocio = request.POST.get('activo_en_negocio') == 'on'
            producto_negocio.visible_en_pos = request.POST.get('visible_en_pos') == 'on'
            producto_negocio.notas_negocio = request.POST.get('notas_negocio')
            producto_negocio.save()
            
            # Actualizar stock si existe
            from apps.inventario.models import StockProducto
            try:
                stock = StockProducto.objects.get(producto_negocio=producto_negocio)
                stock.stock_minimo = request.POST.get('stock_minimo', 0)
                stock.stock_maximo = request.POST.get('stock_maximo') or None
                stock.ubicacion = request.POST.get('ubicacion')
                stock.save()
            except StockProducto.DoesNotExist:
                # Crear stock si no existe y se proporcionan datos
                stock_minimo = request.POST.get('stock_minimo', 0)
                if float(stock_minimo) > 0:
                    StockProducto.objects.create(
                        producto_negocio=producto_negocio,
                        cantidad_actual=0,
                        stock_minimo=stock_minimo,
                        stock_maximo=request.POST.get('stock_maximo') or None,
                        ubicacion=request.POST.get('ubicacion')
                    )
            
            messages.success(request, 'Producto actualizado exitosamente')
            return redirect('ventas:productos_negocio_list', negocio_id=negocio_id)
            
        except ValidationError as e:
            # Manejar errores de validación con mensajes amigables
            if hasattr(e, 'message_dict'):
                for field, field_messages in e.message_dict.items():
                    for message in field_messages:
                        messages.error(request, message)
            else:
                messages.error(request, str(e))
            return self.get(request, negocio_id, producto_id)
        except Exception as e:
            messages.error(request, f'Error al actualizar producto: {str(e)}')
            return self.get(request, negocio_id, producto_id)


class CrearProductoPersonalizadoAjaxView(LoginRequiredMixin, View):
    """Vista AJAX para crear un producto personalizado del negocio"""
    login_url = reverse_lazy('nucleo:login')
    
    def post(self, request, negocio_id):
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Obtener datos del formulario
            nombre_comercial = request.POST.get('nombre_comercial', '').strip()
            codigo_barras = request.POST.get('codigo_barras', '').strip() or None
            marca = request.POST.get('marca', '').strip() or None
            unidad_medida = request.POST.get('unidad_medida')
            
            # Características
            requiere_pesaje = request.POST.get('requiere_pesaje') == 'on'
            aplica_iva = request.POST.get('aplica_iva') == 'on'
            
            # Validaciones básicas
            if not nombre_comercial or not unidad_medida:
                return JsonResponse({
                    'success': False,
                    'message': 'El nombre del producto y la unidad de medida son requeridos'
                })
            
            # Validar código de barras único si se proporciona
            if codigo_barras:
                if ProductoMaestro.objects.filter(codigo_barras=codigo_barras).exists():
                    return JsonResponse({
                        'success': False,
                        'message': f'El código de barras "{codigo_barras}" ya existe'
                    })
            
            # Convertir valores numéricos
            try:
                from decimal import Decimal, InvalidOperation
                precio_compra = Decimal(request.POST.get('precio_compra', 0))
                precio_venta = Decimal(request.POST.get('precio_venta', 0))
                stock_inicial = float(request.POST.get('stock_inicial', 0))
                stock_minimo = float(request.POST.get('stock_minimo', 0))
            except (ValueError, TypeError, InvalidOperation):
                return JsonResponse({
                    'success': False,
                    'message': 'Error en los valores numéricos. Verifica precios y stock.'
                })
            
            sku_local = request.POST.get('sku_local', '').strip() or None
            
            # Generar código único para productos personalizados
            import uuid
            codigo_unico = str(uuid.uuid4())[:8].upper()
            codigo_global = f'CUSTOM-{negocio.id}-{codigo_unico}'
            
            # Generar código de barras automático si no se proporciona
            if not codigo_barras:
                import time
                timestamp = str(int(time.time()))
                codigo_barras = f'299{str(negocio.id)[:4].zfill(4)}{timestamp[-5:]}'
                
                # Verificar que no exista
                while ProductoMaestro.objects.filter(codigo_barras=codigo_barras).exists():
                    import random
                    codigo_barras = f'299{str(negocio.id)[:4].zfill(4)}{random.randint(10000, 99999)}'
            
            # Obtener categoría default
            categoria_default = CategoriaMaestra.objects.filter(activo=True).first()
            if not categoria_default:
                return JsonResponse({
                    'success': False,
                    'message': 'No hay categorías disponibles en el sistema.'
                })
            
            # Crear el producto maestro personalizado
            producto_maestro = ProductoMaestro.objects.create(
                categoria_maestra=categoria_default,
                codigo_global=codigo_global,
                codigo_barras=codigo_barras,
                nombre_comercial=nombre_comercial,
                marca=marca,
                unidad_medida=unidad_medida,
                requiere_pesaje=requiere_pesaje,
                aplica_iva=aplica_iva,
                iva_porcentaje=Decimal('16.00') if aplica_iva else Decimal('0.00')
            )
            
            # Crear la configuración del producto para el negocio
            producto_negocio = ProductoNegocio.objects.create(
                negocio=negocio,
                producto_maestro=producto_maestro,
                precio_compra=precio_compra,
                precio_venta=precio_venta,
                sku_local=sku_local,
                stock_actual=stock_inicial,  # 🔧 CORRECCIÓN: Establecer stock_actual en ProductoNegocio
                stock_minimo=stock_minimo,   # 🔧 CORRECCIÓN: Establecer stock_minimo en ProductoNegocio
                agregado_por=request.user
            )
            
            # Crear stock inicial
            if stock_inicial >= 0 or stock_minimo > 0:
                # Stock management now handled in ProductoNegocio model
                
                stock = StockProducto.objects.create(
                    producto_negocio=producto_negocio,
                    cantidad_actual=stock_inicial,
                    stock_minimo=stock_minimo
                )
                
                # Registrar movimiento inicial si hay stock
                if stock_inicial > 0:
                    MovimientoInventario.objects.create(
                        stock_producto=stock,
                        tipo='entrada',
                        motivo='inicial',
                        cantidad=stock_inicial,
                        cantidad_anterior=0,
                        cantidad_nueva=stock_inicial,
                        usuario=request.user,
                        notas='Stock inicial del producto personalizado'
                    )
            
            return JsonResponse({
                'success': True,
                'message': f'Producto "{nombre_comercial}" creado exitosamente',
                'producto_id': producto_negocio.id
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al crear el producto: {str(e)}'
            })


class BuscarProductosAjaxView(BusquedaRateLimit, LoginRequiredMixin, View):
    """Vista AJAX para búsqueda en tiempo real de productos"""
    login_url = reverse_lazy('nucleo:login')
    
    def get(self, request, negocio_id):
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Obtener término de búsqueda y parámetros
            query = request.GET.get('q', '').strip()
            solo_inventario = request.GET.get('solo_inventario', False)
            
            if len(query) < 2:
                return JsonResponse({
                    'productos': [],
                    'productos_configurados': []
                })
            
            # Buscar productos maestros
            productos_queryset = ProductoMaestro.objects.filter(
                Q(nombre_comercial__icontains=query) |
                Q(codigo_global__icontains=query) |
                Q(codigo_barras__icontains=query) |
                Q(marca__icontains=query),
                activo=True
            ).select_related(
                'categoria_maestra__departamento_maestro'
            )[:10]  # Limitar a 10 resultados
            
            if solo_inventario:
                # Si solo queremos productos de inventario, buscar directamente en ProductoNegocio
                productos_negocio = ProductoNegocio.objects.filter(
                    negocio=negocio,
                    activo_en_negocio=True,
                    maneja_inventario=True,
                    producto_maestro__nombre_comercial__icontains=query
                ).select_related('producto_maestro')[:10]
                
                productos_data = []
                for pn in productos_negocio:
                    productos_data.append({
                        'id': pn.id,
                        'nombre_comercial': pn.producto_maestro.nombre_comercial,
                        'codigo_global': pn.producto_maestro.codigo_global,
                        'stock_actual': float(pn.stock_actual),
                        'stock_minimo': float(pn.stock_minimo),
                        'categoria': pn.producto_maestro.categoria_maestra.nombre,
                        'unidad_medida': pn.producto_maestro.get_unidad_medida_display()
                    })
                
                return JsonResponse({
                    'productos': productos_data,
                    'productos_configurados': []
                })
            
            # Obtener productos ya configurados en el negocio
            productos_configurados = list(
                ProductoNegocio.objects.filter(
                    negocio=negocio,
                    producto_maestro__in=productos_queryset
                ).values_list('producto_maestro_id', flat=True)
            )
            
            # Formatear datos para el frontend
            productos_data = []
            for producto in productos_queryset:
                productos_data.append({
                    'id': producto.id,
                    'nombre_comercial': producto.nombre_comercial,
                    'codigo_global': producto.codigo_global,
                    'codigo_barras': producto.codigo_barras,
                    'marca': producto.marca,
                    'categoria': producto.categoria_maestra.nombre,
                    'unidad_medida': producto.get_unidad_medida_display(),
                    'requiere_pesaje': producto.requiere_pesaje
                })
            
            return JsonResponse({
                'productos': productos_data,
                'productos_configurados': productos_configurados
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Error en búsqueda: {str(e)}'
            }, status=500)


class InventarioView(LoginRequiredMixin, TemplateView):
    """Vista principal del inventario"""
    template_name = 'ventas/inventario.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Filtros
        search = self.request.GET.get('search', '')
        categoria_id = self.request.GET.get('categoria', '')
        estado_stock = self.request.GET.get('estado_stock', 'todos')
        
        # Query base de productos con stock
        productos_queryset = ProductoNegocio.objects.filter(
            negocio=negocio,
            activo_en_negocio=True,
            maneja_inventario=True
        ).select_related('producto_maestro__categoria_maestra')
        
        # Aplicar filtros
        if search:
            productos_queryset = productos_queryset.filter(
                Q(producto_maestro__nombre_comercial__icontains=search) |
                Q(producto_maestro__codigo_global__icontains=search) |
                Q(sku_local__icontains=search)
            )
        
        if categoria_id:
            productos_queryset = productos_queryset.filter(
                producto_maestro__categoria_maestra_id=categoria_id
            )
        
        if estado_stock == 'bajo':
            productos_queryset = productos_queryset.filter(
                stock_actual__lte=F('stock_minimo')
            )
        elif estado_stock == 'agotado':
            productos_queryset = productos_queryset.filter(stock_actual=0)
        elif estado_stock == 'normal':
            productos_queryset = productos_queryset.filter(
                stock_actual__gt=F('stock_minimo')
            )
        
        # Paginación
        paginator = Paginator(productos_queryset.order_by(
            'producto_maestro__nombre_comercial'
        ), 25)
        page = self.request.GET.get('page')
        productos = paginator.get_page(page)
        
        # Estadísticas
        total_productos = productos_queryset.count()
        productos_bajo_stock = productos_queryset.filter(
            stock_actual__lte=F('stock_minimo')
        ).count()
        productos_agotados = productos_queryset.filter(stock_actual=0).count()
        productos_stock_normal = total_productos - productos_bajo_stock
        
        # Categorías para el filtro
        categorias = CategoriaMaestra.objects.filter(
            productos__configuraciones_negocio__negocio=negocio,
            productos__configuraciones_negocio__maneja_inventario=True
        ).distinct().order_by('nombre')
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'productos': productos,
            'categorias': categorias,
            'search': search,
            'categoria_id': categoria_id,
            'estado_stock': estado_stock,
            'total_productos': total_productos,
            'productos_bajo_stock': productos_bajo_stock,
            'productos_agotados': productos_agotados,
            'productos_stock_normal': productos_stock_normal,
        })
        
        return context


class AjustesInventarioView(LoginRequiredMixin, TemplateView):
    """Vista para realizar ajustes de inventario"""
    template_name = 'ventas/ajustes_inventario.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Obtener movimientos recientes
        movimientos_recientes = MovimientoInventario.objects.filter(
            producto_negocio__negocio=negocio
        ).select_related(
            'producto_negocio__producto_maestro',
            'usuario'
        ).order_by('-fecha')[:20]
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'movimientos_recientes': movimientos_recientes,
        })
        
        return context


class ReportesInventarioView(LoginRequiredMixin, TemplateView):
    """Vista para reportes de inventario"""
    template_name = 'ventas/reportes_inventario.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Calcular valor del inventario
        productos = ProductoNegocio.objects.filter(
            negocio=negocio,
            activo_en_negocio=True,
            maneja_inventario=True
        )
        
        valor_inventario_compra = sum(
            p.stock_actual * p.precio_compra for p in productos
        )
        valor_inventario_venta = sum(
            p.stock_actual * p.precio_venta for p in productos
        )
        
        # Productos más vendidos (basado en movimientos)
        from django.db.models import Sum
        productos_mas_vendidos = MovimientoInventario.objects.filter(
            producto_negocio__negocio=negocio,
            tipo_movimiento='venta'
        ).values(
            'producto_negocio__producto_maestro__nombre_comercial'
        ).annotate(
            total_vendido=Sum('cantidad')
        ).order_by('-total_vendido')[:10]
        
        # Calcular ganancia potencial
        ganancia_potencial = valor_inventario_venta - valor_inventario_compra
        
        # Datos por categorías para gráficas
        valores_por_categoria = {}
        for producto in productos:
            categoria = producto.producto_maestro.categoria_maestra.nombre if producto.producto_maestro.categoria_maestra else 'Sin Categoría'
            
            if categoria not in valores_por_categoria:
                valores_por_categoria[categoria] = {
                    'valor_compra': 0,
                    'valor_venta': 0,
                    'ganancia': 0
                }
            
            valor_compra = float(producto.stock_actual * producto.precio_compra) if producto.precio_compra else 0
            valor_venta = float(producto.stock_actual * producto.precio_venta) if producto.precio_venta else 0
            
            valores_por_categoria[categoria]['valor_compra'] += valor_compra
            valores_por_categoria[categoria]['valor_venta'] += valor_venta
            valores_por_categoria[categoria]['ganancia'] += (valor_venta - valor_compra)
        
        # Convertir a formato para JSON
        from django.core.serializers.json import DjangoJSONEncoder
        import json
        
        categorias_datos = []
        for categoria, datos in valores_por_categoria.items():
            categorias_datos.append({
                'categoria': categoria,
                'valor_compra': datos['valor_compra'],
                'valor_venta': datos['valor_venta'],
                'ganancia': datos['ganancia']
            })
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'valor_inventario_compra': valor_inventario_compra,
            'valor_inventario_venta': valor_inventario_venta,
            'ganancia_potencial': ganancia_potencial,
            'productos_mas_vendidos': productos_mas_vendidos,
            'categorias_inventario': json.dumps(categorias_datos, cls=DjangoJSONEncoder),
        })
        
        return context


class AlertasStockView(LoginRequiredMixin, TemplateView):
    """Vista para alertas de stock"""
    template_name = 'ventas/alertas_stock.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Productos con stock bajo
        productos_stock_bajo = ProductoNegocio.objects.filter(
            negocio=negocio,
            activo_en_negocio=True,
            maneja_inventario=True,
            stock_actual__lte=F('stock_minimo')
        ).select_related('producto_maestro').order_by('stock_actual')
        
        # Productos agotados
        productos_agotados = productos_stock_bajo.filter(stock_actual=0)
        
        # Productos con stock bajo (sin incluir agotados)
        productos_solo_stock_bajo = productos_stock_bajo.filter(stock_actual__gt=0)
        
        # 🆕 Alertas de inventario del negocio (incluye ventas de emergencia)
        from apps.inventario.models import AlertaInventario
        alertas_inventario = AlertaInventario.objects.filter(
            stock_producto__producto_negocio__negocio=negocio,
            activa=True
        ).select_related(
            'stock_producto__producto_negocio__producto_maestro'
        ).order_by('-fecha_creacion')
        
        # 🆕 Separar alertas por tipo
        alertas_emergencia = alertas_inventario.filter(tipo='venta_emergencia')
        alertas_stock_bajo = alertas_inventario.filter(tipo__in=['stock_bajo', 'sin_stock'])
        alertas_otros = alertas_inventario.exclude(tipo__in=['venta_emergencia', 'stock_bajo', 'sin_stock'])
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'productos_stock_bajo': productos_stock_bajo,
            'productos_agotados': productos_agotados,
            'productos_solo_stock_bajo': productos_solo_stock_bajo,
            'cantidad_stock_bajo': productos_solo_stock_bajo.count(),
            # 🆕 Nuevos datos de alertas
            'alertas_inventario': alertas_inventario,
            'alertas_emergencia': alertas_emergencia,
            'alertas_stock_bajo_sistema': alertas_stock_bajo,
            'alertas_otros': alertas_otros,
            'cantidad_alertas_emergencia': alertas_emergencia.count(),
        })
        
        return context


class AjustarStockAjaxView(InventarioRateLimit, LoginRequiredMixin, View):
    """Vista AJAX para ajustar stock de productos"""
    
    def post(self, request, *args, **kwargs):
        
        try:
            # Obtener cliente y negocio
            cliente = get_object_or_404(Cliente, email=request.user.email)
            negocio_id = kwargs.get('negocio_id')
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Validar datos del request
            from decimal import Decimal, InvalidOperation
            producto_id = request.POST.get('producto_id')
            
            # Validar producto_id
            if not producto_id:
                return JsonResponse({
                    'success': False,
                    'message': 'ID de producto requerido'
                }, status=400)
            
            try:
                producto_id = int(producto_id)
            except (ValueError, TypeError):
                return JsonResponse({
                    'success': False,
                    'message': 'ID de producto inválido'
                }, status=400)
            
            # Validar cantidad
            try:
                cantidad = Decimal(str(request.POST.get('cantidad', 0)))
                if cantidad < 0:
                    return JsonResponse({
                        'success': False,
                        'message': 'La cantidad no puede ser negativa'
                    }, status=400)
            except (InvalidOperation, ValueError):
                return JsonResponse({
                    'success': False,
                    'message': 'Cantidad inválida'
                }, status=400)
            
            # Validar tipo de movimiento
            tipo_movimiento = request.POST.get('tipo_movimiento', 'ajuste')
            tipos_validos = ['entrada', 'venta', 'ajuste', 'devolucion', 'merma', 'traspaso']
            if tipo_movimiento not in tipos_validos:
                return JsonResponse({
                    'success': False,
                    'message': 'Tipo de movimiento inválido'
                }, status=400)
            
            # Validar motivo (longitud máxima)
            motivo = request.POST.get('motivo', '').strip()
            if len(motivo) > 200:
                return JsonResponse({
                    'success': False,
                    'message': 'El motivo no puede exceder 200 caracteres'
                }, status=400)
            
            
            # Validar producto
            try:
                producto = ProductoNegocio.objects.get(
                    id=producto_id,
                    negocio=negocio,
                    maneja_inventario=True
                )
                
            except ProductoNegocio.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'message': f'Producto no encontrado (ID: {producto_id})'
                }, status=404)
            
            # Realizar ajuste
            resultado_ajuste = producto.ajustar_stock(
                cantidad=cantidad,
                tipo_movimiento=tipo_movimiento,
                motivo=motivo,
                usuario=request.user
            )
            
            # Recargar producto desde BD para obtener el valor actualizado
            producto.refresh_from_db()
            
            if resultado_ajuste:
                response_data = {
                    'success': True,
                    'message': 'Stock ajustado correctamente',
                    'nuevo_stock': float(producto.stock_actual)
                }
                return JsonResponse(response_data)
            else:
                error_msg = 'No se pudo ajustar el stock'
                return JsonResponse({
                    'success': False,
                    'message': error_msg
                }, status=400)
                
        except Exception as e:
            import traceback
            return JsonResponse({
                'success': False,
                'message': f'Error al ajustar stock: {str(e)}'
            }, status=500)


class ContadorAlertasAjaxView(LoginRequiredMixin, View):
    """Vista AJAX para obtener contador de alertas de stock"""
    
    def get(self, request, *args, **kwargs):
        try:
            # Obtener cliente y negocio
            cliente = get_object_or_404(Cliente, email=request.user.email)
            negocio_id = kwargs.get('negocio_id')
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Productos con stock bajo
            productos_stock_bajo = ProductoNegocio.objects.filter(
                negocio=negocio,
                activo_en_negocio=True,
                maneja_inventario=True,
                stock_actual__lte=F('stock_minimo')
            )
            
            # Productos agotados
            productos_agotados = productos_stock_bajo.filter(stock_actual=0)
            cantidad_agotados = productos_agotados.count()
            
            # Productos con stock bajo (sin incluir agotados)
            cantidad_stock_bajo = productos_stock_bajo.filter(stock_actual__gt=0).count()
            
            # Total de alertas
            total_alertas = cantidad_agotados + cantidad_stock_bajo
            
            return JsonResponse({
                'success': True,
                'agotados': cantidad_agotados,
                'stock_bajo': cantidad_stock_bajo,
                'total': total_alertas
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al obtener alertas: {str(e)}'
            }, status=500)


class MovimientosProductoView(LoginRequiredMixin, TemplateView):
    """Vista para ver el historial de movimientos de un producto específico"""
    template_name = 'ventas/movimientos_producto.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        from django.core.paginator import Paginator
        from django.db.models import Q
        from datetime import datetime, timedelta
        
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Obtener el producto
        producto_id = self.kwargs.get('producto_id')
        producto = get_object_or_404(
            ProductoNegocio, 
            id=producto_id, 
            negocio=negocio
        )
        
        # Obtener movimientos del producto
        movimientos = MovimientoInventario.objects.filter(
            producto_negocio=producto
        ).select_related('usuario').order_by('-fecha')
        
        # Filtros
        tipo_movimiento = self.request.GET.get('tipo')
        fecha_inicio = self.request.GET.get('fecha_inicio')
        fecha_fin = self.request.GET.get('fecha_fin')
        busqueda = self.request.GET.get('q')
        
        # Aplicar filtros
        if tipo_movimiento:
            movimientos = movimientos.filter(tipo_movimiento=tipo_movimiento)
        
        if fecha_inicio:
            try:
                fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d')
                movimientos = movimientos.filter(fecha__gte=fecha_inicio)
            except ValueError:
                pass
        
        if fecha_fin:
            try:
                fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d')
                fecha_fin = fecha_fin.replace(hour=23, minute=59, second=59)
                movimientos = movimientos.filter(fecha__lte=fecha_fin)
            except ValueError:
                pass
        
        if busqueda:
            movimientos = movimientos.filter(
                Q(motivo__icontains=busqueda) |
                Q(usuario__first_name__icontains=busqueda) |
                Q(usuario__last_name__icontains=busqueda) |
                Q(usuario__email__icontains=busqueda)
            )
        
        # Estadísticas del producto
        total_entradas = movimientos.filter(
            tipo_movimiento__in=['entrada', 'devolucion']
        ).aggregate(
            total=Sum('cantidad')
        )['total'] or 0
        
        total_salidas = movimientos.filter(
            tipo_movimiento__in=['venta', 'merma']
        ).aggregate(
            total=Sum(F('cantidad') * -1)
        )['total'] or 0
        
        total_ajustes = movimientos.filter(
            tipo_movimiento='ajuste'
        ).count()
        
        # Obtener movimientos para el gráfico
        from datetime import datetime
        hace_30_dias = datetime.now() - timedelta(days=30)
        
        # Primero intentar con los últimos 30 días
        movimientos_grafico = MovimientoInventario.objects.filter(
            producto_negocio=producto,
            fecha__gte=hace_30_dias
        ).values('fecha', 'stock_nuevo', 'tipo_movimiento', 'cantidad').order_by('fecha')
        
        movimientos_grafico_list = list(movimientos_grafico)
        
        # Si no hay datos de los últimos 30 días, obtener los últimos 20 movimientos
        if not movimientos_grafico_list:
            movimientos_grafico = MovimientoInventario.objects.filter(
                producto_negocio=producto
            ).values('fecha', 'stock_nuevo', 'tipo_movimiento', 'cantidad').order_by('-fecha')[:20]
            
            # Invertir el orden para que estén cronológicos
            movimientos_grafico_list = list(reversed(list(movimientos_grafico)))
            print(f"DEBUG: No hay movimientos en 30 días, usando últimos {len(movimientos_grafico_list)} movimientos")
        else:
            print(f"DEBUG: Movimientos en últimos 30 días: {len(movimientos_grafico_list)}")
        
        if movimientos_grafico_list:
            print(f"DEBUG: Primer movimiento: {movimientos_grafico_list[0]['fecha']}")
            print(f"DEBUG: Último movimiento: {movimientos_grafico_list[-1]['fecha']}")
            
            # Serializar fechas para JSON
            import json
            from django.core.serializers.json import DjangoJSONEncoder
            for mov in movimientos_grafico_list:
                # Convertir Decimal a float para JSON
                mov['stock_nuevo'] = float(mov['stock_nuevo']) if mov['stock_nuevo'] else 0
                mov['cantidad'] = float(mov['cantidad']) if mov['cantidad'] else 0
            
            # Convertir a JSON string para el template
            movimientos_grafico_json = json.dumps(movimientos_grafico_list, cls=DjangoJSONEncoder)
        else:
            movimientos_grafico_json = '[]'
        
        # Paginación
        paginator = Paginator(movimientos, 20)  # 20 movimientos por página
        page_number = self.request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context.update({
            'negocio': negocio,
            'producto': producto,
            'page_obj': page_obj,
            'movimientos': page_obj,
            'total_movimientos': movimientos.count(),
            'total_entradas': total_entradas,
            'total_salidas': abs(total_salidas),
            'total_ajustes': total_ajustes,
            'movimientos_grafico': movimientos_grafico_list,
            'movimientos_grafico_json': movimientos_grafico_json,
            # Filtros actuales
            'tipo_movimiento_actual': tipo_movimiento,
            'fecha_inicio_actual': fecha_inicio,
            'fecha_fin_actual': fecha_fin,
            'busqueda_actual': busqueda,
            # Tipos de movimiento para el filtro
            'tipos_movimiento': [
                ('entrada', 'Entrada'),
                ('venta', 'Venta'),
                ('ajuste', 'Ajuste'),
                ('merma', 'Merma'),
                ('devolucion', 'Devolución'),
            ]
        })
        
        return context


class POSView(LoginRequiredMixin, TemplateView):
    """Vista principal del Punto de Venta"""
    template_name = 'ventas/pos.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Obtener productos del negocio para POS ordenados por más vendidos
        from django.db.models import Sum, Case, When, IntegerField, F
        productos_pos = ProductoNegocio.objects.filter(
            negocio=negocio,
            activo_en_negocio=True,
            visible_en_pos=True
        ).select_related(
            'producto_maestro__categoria_maestra__departamento_maestro',
            'stock'
        ).annotate(
            # Contar total de ventas por producto
            total_vendido=Sum(
                Case(
                    When(detalleventa__venta__estado='completada', then=F('detalleventa__cantidad')),
                    default=0,
                    output_field=IntegerField()
                )
            )
        ).order_by('-total_vendido', 'producto_maestro__nombre_comercial')[:30]  # 🆕 Top 30 más vendidos
        
        # Obtener categorías con productos
        categorias = CategoriaMaestra.objects.filter(
            productos__configuraciones_negocio__negocio=negocio,
            productos__configuraciones_negocio__visible_en_pos=True,
            productos__configuraciones_negocio__activo_en_negocio=True
        ).distinct().order_by('nombre')
        
        # Configuración del tipo de negocio para personalización
        tipo_configs = {
            'abarrotes': {
                'titulo_pos': 'Punto de Venta',
                'icono_principal': 'shop',
                'nombre_venta': 'Venta',
                'nombre_producto': 'Producto'
            },
            'farmacia': {
                'titulo_pos': 'Farmacia POS',
                'icono_principal': 'capsule',
                'nombre_venta': 'Venta',
                'nombre_producto': 'Medicamento'
            },
            'ferreteria': {
                'titulo_pos': 'Ferretería POS',
                'icono_principal': 'tools',
                'nombre_venta': 'Venta',
                'nombre_producto': 'Artículo'
            }
        }
        
        tipo_negocio = negocio.tipo_negocio.codigo if negocio.tipo_negocio else 'abarrotes'
        config_tipo = tipo_configs.get(tipo_negocio, tipo_configs['abarrotes'])
        
        context.update({
            'cliente': cliente,
            'negocio': negocio,
            'productos_pos': productos_pos,
            'categorias': categorias,
            'tipo_negocio': tipo_negocio,
            'config_tipo': config_tipo,
            'es_cliente_saas': True  # Siempre es SaaS en nuestro sistema
        })
        
        return context


class ProcesarVentaAjaxView(VentasRateLimit, LoginRequiredMixin, View):
    """Vista AJAX para procesar una venta"""
    login_url = reverse_lazy('nucleo:login')
    
    def post(self, request, negocio_id):
        import json
        from decimal import Decimal, InvalidOperation
        from django.db import transaction
        from django.core.validators import validate_email
        # Stock management now handled in ProductoNegocio model
        
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Validar Content-Type
            if request.content_type != 'application/json':
                return JsonResponse({
                    'success': False,
                    'message': 'Content-Type debe ser application/json'
                }, status=400)
            
            # Parsear y validar datos de la venta
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({
                    'success': False,
                    'message': 'JSON inválido'
                }, status=400)
                
            carrito = data.get('carrito', [])
            emergency_sales = data.get('emergency_sales', [])
            metodo_pago = data.get('metodo_pago', 'efectivo')
            
            # 🚨 DEBUG: Log de datos recibidos
            print(f"🔍 PROCESAR VENTA DEBUG:")
            print(f"   - Carrito: {len(carrito)} items")
            print(f"   - Emergency sales IDs: {emergency_sales}")
            print(f"   - Método pago: {metodo_pago}")
            
            # Validar método de pago
            metodos_validos = ['efectivo', 'tarjeta_debito', 'tarjeta_credito', 'transferencia']
            if metodo_pago not in metodos_validos:
                return JsonResponse({
                    'success': False,
                    'message': 'Método de pago inválido'
                }, status=400)
            
            # Validar y convertir montos
            try:
                dinero_recibido = Decimal(str(data.get('dinero_recibido', 0)))
                descuento = Decimal(str(data.get('descuento', 0)))
                
                if dinero_recibido < 0:
                    return JsonResponse({
                        'success': False,
                        'message': 'El dinero recibido no puede ser negativo'
                    }, status=400)
                    
                if descuento < 0:
                    return JsonResponse({
                        'success': False,
                        'message': 'El descuento no puede ser negativo'
                    }, status=400)
                    
            except (InvalidOperation, ValueError):
                return JsonResponse({
                    'success': False,
                    'message': 'Montos inválidos'
                }, status=400)
            
            if not carrito:
                return JsonResponse({
                    'success': False,
                    'message': 'El carrito está vacío'
                })
            
            # Iniciar transacción con timeout
            with transaction.atomic():
                # Generar folio único de forma más segura
                import datetime
                from django.db import connection
                
                # Configurar timeout para SQLite
                if connection.vendor == 'sqlite':
                    with connection.cursor() as cursor:
                        cursor.execute('PRAGMA busy_timeout = 30000')  # 30 segundos
                
                ahora = datetime.datetime.now()
                # Usar select_for_update para evitar condiciones de carrera
                ultimo_numero = Venta.objects.select_for_update().filter(
                    negocio=negocio,
                    fecha__date=ahora.date()
                ).count() + 1
                folio = f"{str(negocio.id)[:8]}-{ahora.strftime('%Y%m%d')}-{ultimo_numero:04d}"
                
                # Calcular totales
                subtotal = Decimal('0')
                iva_total = Decimal('0')
                
                # Validar disponibilidad de productos
                detalles_venta = []
                for item in carrito:
                    # Convertir el ID a entero si viene como string
                    producto_id = int(item['id']) if isinstance(item['id'], str) else item['id']
                    
                    # 🔧 Asegurar que emergency_sales también sean enteros para comparación
                    emergency_sales_int = [int(x) for x in emergency_sales]
                    
                    # 🔍 VALIDACIÓN: Verificar existencia del producto
                    try:
                        producto_negocio = ProductoNegocio.objects.get(
                            id=producto_id, 
                            negocio=negocio
                        )
                    except ProductoNegocio.DoesNotExist:
                        # Saltar productos que no existen (datos corruptos del carrito)
                        print(f"⚠️ SALTANDO producto inexistente ID: {producto_id} del carrito")
                        continue
                    except Exception as e:
                        print(f"❌ ERROR al buscar producto {producto_id}: {str(e)}")
                        continue
                    
                    cantidad = Decimal(str(item['cantidad']))
                    precio_unitario = Decimal(str(item['precio']))
                    is_emergency_sale = producto_id in emergency_sales_int  # 🆕 Verificar si es venta de emergencia
                    
                    # 🚨 DEBUG: Log detallado por producto
                    print(f"📦 PRODUCTO {producto_id}:")
                    print(f"   - Nombre: {producto_negocio.producto_maestro.nombre_comercial}")
                    print(f"   - Stock actual: {producto_negocio.stock_actual}")
                    print(f"   - Maneja inventario: {producto_negocio.maneja_inventario}")
                    print(f"   - Permite venta sin stock: {producto_negocio.permite_venta_sin_stock}")
                    print(f"   - ¿Es venta de emergencia?: {is_emergency_sale}")
                    print(f"   - Disponible para venta: {producto_negocio.disponible_para_venta}")
                    print(f"   - Activo en negocio: {producto_negocio.activo_en_negocio}")
                    print(f"   - Visible en POS: {producto_negocio.visible_en_pos}")
                    
                    # Validar stock si el producto lo maneja y NO es venta de emergencia
                    if producto_negocio.maneja_inventario and not is_emergency_sale:
                        # Para ventas normales, validar disponibilidad completa
                        if not producto_negocio.disponible_para_venta:
                            return JsonResponse({
                                'success': False,
                                'message': f'Producto {producto_negocio.producto_maestro.nombre_comercial} no disponible'
                            })
                        
                        if producto_negocio.stock_actual < cantidad and not producto_negocio.permite_venta_sin_stock:
                            return JsonResponse({
                                'success': False,
                                'message': f'Stock insuficiente para {producto_negocio.producto_maestro.nombre_comercial}. Stock disponible: {producto_negocio.stock_actual}'
                            })
                    elif is_emergency_sale:
                        # Para ventas de emergencia, solo validar que el producto esté activo
                        if not producto_negocio.activo_en_negocio or not producto_negocio.visible_en_pos:
                            return JsonResponse({
                                'success': False,
                                'message': f'Producto {producto_negocio.producto_maestro.nombre_comercial} no está activo'
                            })
                    
                    stock = None  # Mantenemos compatibilidad
                    
                    # Calcular línea
                    subtotal_linea = cantidad * precio_unitario
                    
                    # Calcular IVA si aplica
                    if producto_negocio.aplica_iva_local is not None:
                        aplica_iva = producto_negocio.aplica_iva_local
                    else:
                        aplica_iva = producto_negocio.producto_maestro.aplica_iva
                    
                    if aplica_iva:
                        iva_linea = subtotal_linea * Decimal('0.16')
                    else:
                        iva_linea = Decimal('0')
                    
                    total_linea = subtotal_linea + iva_linea
                    
                    subtotal += subtotal_linea
                    iva_total += iva_linea
                    
                    detalles_venta.append({
                        'producto_negocio': producto_negocio,
                        'cantidad': cantidad,
                        'precio_unitario': precio_unitario,
                        'subtotal': subtotal_linea,
                        'iva_linea': iva_linea,
                        'total_linea': total_linea,
                        'stock': stock,
                        'is_emergency_sale': is_emergency_sale  # 🆕 Marcador de venta de emergencia
                    })
                
                # Aplicar descuento al subtotal
                subtotal_con_descuento = subtotal - descuento
                total = subtotal_con_descuento + iva_total
                
                # Crear la venta
                venta = Venta.objects.create(
                    negocio=negocio,
                    cajero=request.user,
                    folio=folio,
                    subtotal=subtotal,
                    descuento=descuento,
                    iva_total=iva_total,
                    total=total,
                    metodo_pago=metodo_pago,
                    dinero_recibido=dinero_recibido if metodo_pago == 'efectivo' else total,
                    cambio=dinero_recibido - total if metodo_pago == 'efectivo' else Decimal('0'),
                    estado='completada'
                )
                
                # 🆕 Crear alertas de inventario para ventas de emergencia
                from apps.inventario.models import AlertaInventario, StockProducto
                for detalle in detalles_venta:
                    if detalle['is_emergency_sale']:
                        try:
                            # Buscar o crear el stock del producto
                            stock_producto, created = StockProducto.objects.get_or_create(
                                producto_negocio=detalle['producto_negocio'],
                                defaults={'cantidad_actual': 0}
                            )
                            
                            # Crear alerta de venta de emergencia
                            AlertaInventario.objects.create(
                                stock_producto=stock_producto,
                                tipo='venta_emergencia',
                                prioridad='alta',
                                mensaje=f"Venta de emergencia: {detalle['cantidad']:.2f} unidades de {detalle['producto_negocio'].producto_maestro.nombre_comercial} vendidas sin stock registrado. Folio: {folio}. Precio: ${detalle['precio_unitario']:.2f}. Cajero: {request.user.get_full_name() or request.user.username}",
                                activa=True
                            )
                        except Exception as e:
                            # Log del error pero no detenemos la venta
                            print(f"Error al crear alerta de emergencia: {e}")
                
                # Crear detalles de venta y actualizar stock
                for detalle in detalles_venta:
                    # Crear detalle de venta
                    DetalleVenta.objects.create(
                        venta=venta,
                        producto_negocio=detalle['producto_negocio'],
                        cantidad=detalle['cantidad'],
                        precio_unitario=detalle['precio_unitario'],
                        subtotal=detalle['subtotal'],
                        iva_linea=detalle['iva_linea'],
                        total_linea=detalle['total_linea']
                    )
                    
                    # Actualizar stock del producto
                    producto_negocio = detalle['producto_negocio']
                    if producto_negocio.maneja_inventario:
                        # Usar el método ajustar_stock del modelo
                        producto_negocio.ajustar_stock(
                            cantidad=detalle['cantidad'],
                            tipo_movimiento='venta',
                            motivo=f'Venta folio {folio}',
                            usuario=request.user
                        )
                
                # Preparar respuesta con datos del ticket
                ticket_data = {
                    'folio': folio,
                    'fecha': venta.fecha.strftime('%d/%m/%Y %H:%M'),
                    'cajero': request.user.get_full_name() or request.user.username,
                    'items': [{
                        'nombre': d['producto_negocio'].producto_maestro.nombre_comercial,
                        'cantidad': float(d['cantidad']),
                        'precio': float(d['precio_unitario']),
                        'total': float(d['total_linea'])
                    } for d in detalles_venta],
                    'subtotal': float(subtotal),
                    'descuento': float(descuento),
                    'iva': float(iva_total),
                    'total': float(total),
                    'metodo_pago': metodo_pago,
                    'dinero_recibido': float(dinero_recibido),
                    'cambio': float(venta.cambio)
                }
                
                return JsonResponse({
                    'success': True,
                    'message': 'Venta procesada exitosamente',
                    'venta_id': str(venta.id),
                    'folio': folio,
                    'ticket': ticket_data
                })
                
        except Exception as e:
            import traceback
            from django.db import OperationalError, IntegrityError
            
            error_message = str(e)
            print(f"Error al procesar venta: {error_message}")
            print(traceback.format_exc())
            
            # Manejo específico para errores de base de datos
            if isinstance(e, OperationalError):
                if 'database is locked' in error_message.lower():
                    error_message = 'La base de datos está temporalmente ocupada. Por favor intente nuevamente.'
                else:
                    error_message = 'Error de base de datos. Intente nuevamente en unos segundos.'
            elif isinstance(e, IntegrityError):
                error_message = 'Error de integridad de datos. Verifique que los productos aún estén disponibles.'
            else:
                error_message = 'Error inesperado al procesar la venta. Contacte al administrador si persiste.'
            
            return JsonResponse({
                'success': False,
                'message': error_message
            }, status=500)


class POSCorteCajaView(LoginRequiredMixin, TemplateView):
    """Vista para el corte de caja del POS"""
    template_name = 'ventas/pos_corte_caja.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente y negocio
        cliente = get_object_or_404(Cliente, email=self.request.user.email)
        negocio_id = self.kwargs.get('negocio_id')
        negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
        
        # Agregar contexto del negocio
        context['negocio'] = negocio
        context['cliente'] = cliente
        context['es_cliente_saas'] = True
        
        # Obtener configuración del tipo de negocio
        context['config_tipo'] = {
            'titulo_pos': 'Corte de Caja',
            'nombre_producto': 'producto',
            'texto_busqueda': 'Buscar producto'
        }
        
        # TODO: Agregar datos reales de ventas y movimientos del día
        # Por ahora usamos datos de ejemplo
        context['ventas_del_dia'] = []
        context['movimientos_caja'] = []
        context['total_efectivo'] = 0
        context['total_tarjeta'] = 0
        context['total_ventas'] = 0
        
        return context


class ResolverAlertaAjaxView(LoginRequiredMixin, View):
    """Vista AJAX para resolver alertas de inventario"""
    login_url = reverse_lazy('nucleo:login')
    
    def post(self, request, negocio_id, alerta_id):
        try:
            # Obtener cliente y negocio
            cliente = Cliente.objects.get(email=request.user.email)
            negocio = get_object_or_404(Negocio, id=negocio_id, cliente=cliente, activo=True)
            
            # Obtener la alerta
            from apps.inventario.models import AlertaInventario
            
            alerta = get_object_or_404(
                AlertaInventario,
                id=alerta_id,
                stock_producto__producto_negocio__negocio=negocio
            )
            
            # Verificar que la alerta esté activa
            if not alerta.activa:
                return JsonResponse({
                    'success': False,
                    'message': 'Esta alerta ya ha sido resuelta'
                })
            
            # Usar el método resolver del modelo
            notas = request.POST.get('notas', 'Resuelta desde la interfaz de alertas')
            alerta.resolver(usuario=request.user, notas=notas)
            
            return JsonResponse({
                'success': True,
                'message': 'Alerta marcada como resuelta correctamente',
                'alerta_id': alerta_id
            })
            
        except AlertaInventario.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Alerta no encontrada'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al resolver la alerta: {str(e)}'
            })