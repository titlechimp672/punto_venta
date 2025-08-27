from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, FormView, View
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from django.http import JsonResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Cliente, Negocio
from .forms import RegistroClienteForm, LoginForm, CrearNegocioForm


class LandingView(TemplateView):
    """Página de inicio/landing del sistema"""
    template_name = 'nucleo/landing.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Sistema Punto de Venta'
        return context


class RegistroClienteView(FormView):
    """Vista para registro de nuevos clientes"""
    template_name = 'nucleo/registro_cliente.html'
    form_class = RegistroClienteForm
    success_url = reverse_lazy('nucleo:login')
    
    def form_valid(self, form):
        # Crear usuario Django
        user = User.objects.create_user(
            username=form.cleaned_data['email'],
            email=form.cleaned_data['email'],
            first_name=form.cleaned_data['nombre'].split()[0],
            last_name=' '.join(form.cleaned_data['nombre'].split()[1:]) if len(form.cleaned_data['nombre'].split()) > 1 else '',
            password=form.cleaned_data['password']
        )
        
        # Crear cliente
        cliente = Cliente.objects.create(
            email=form.cleaned_data['email'],
            nombre=form.cleaned_data['nombre'],
            telefono=form.cleaned_data.get('telefono', ''),
            rfc=form.cleaned_data.get('rfc', '') or None,
        )
        
        messages.success(self.request, 'Cuenta creada exitosamente. Ahora puedes iniciar sesión.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class LoginView(FormView):
    """Vista para login de clientes"""
    template_name = 'nucleo/login.html'
    form_class = LoginForm
    success_url = reverse_lazy('nucleo:dashboard_cliente')
    
    def form_valid(self, form):
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        
        user = authenticate(self.request, username=email, password=password)
        if user is not None:
            login(self.request, user)
            return super().form_valid(form)
        else:
            messages.error(self.request, 'Credenciales incorrectas.')
            return self.form_invalid(form)
    
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('nucleo:dashboard_cliente')
        return super().get(request, *args, **kwargs)


class LogoutView(TemplateView):
    """Vista para logout"""
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect('nucleo:landing')


class DashboardClienteView(LoginRequiredMixin, TemplateView):
    """Dashboard principal del cliente después del login"""
    template_name = 'nucleo/dashboard_cliente.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente
        try:
            cliente = Cliente.objects.get(email=self.request.user.email)
            context['cliente'] = cliente
            
            # Obtener negocios con estadísticas
            negocios_con_stats = []
            for negocio in cliente.negocios.filter(activo=True):
                # Importar modelos aquí para evitar importación circular
                from apps.ventas.models import ProductoNegocio, Venta
                from django.db.models import Sum, Count
                from datetime import datetime, timedelta
                
                # Estadísticas de productos
                total_productos = ProductoNegocio.objects.filter(
                    negocio=negocio, 
                    activo_en_negocio=True
                ).count()
                
                # Estadísticas de ventas (último mes)
                fecha_inicio = datetime.now() - timedelta(days=30)
                ventas_stats = Venta.objects.filter(
                    negocio=negocio,
                    estado='completada',
                    fecha__gte=fecha_inicio
                ).aggregate(
                    total_ventas=Count('id'),
                    total_ingresos=Sum('total')
                )
                
                # Ventas del día actual
                hoy = datetime.now().date()
                ventas_hoy = Venta.objects.filter(
                    negocio=negocio,
                    estado='completada',
                    fecha__date=hoy
                ).aggregate(
                    ventas_hoy=Count('id'),
                    ingresos_hoy=Sum('total')
                )
                
                negocio_data = {
                    'negocio': negocio,
                    'stats': {
                        'total_productos': total_productos,
                        'total_ventas': ventas_stats['total_ventas'] or 0,
                        'total_ingresos': float(ventas_stats['total_ingresos'] or 0),
                        'ventas_hoy': ventas_hoy['ventas_hoy'] or 0,
                        'ingresos_hoy': float(ventas_hoy['ingresos_hoy'] or 0),
                    }
                }
                negocios_con_stats.append(negocio_data)
            
            context['negocios_con_stats'] = negocios_con_stats
            context['negocios'] = cliente.negocios.filter(activo=True)  # Mantener compatibilidad
            
        except Cliente.DoesNotExist:
            context['cliente'] = None
            context['negocios'] = []
            context['negocios_con_stats'] = []
        
        return context


class CrearNegocioView(LoginRequiredMixin, FormView):
    """Vista para crear un nuevo negocio"""
    template_name = 'nucleo/crear_negocio.html'
    form_class = CrearNegocioForm
    success_url = reverse_lazy('nucleo:dashboard_cliente')
    login_url = reverse_lazy('nucleo:login')
    
    def form_valid(self, form):
        # Obtener cliente actual
        try:
            cliente = Cliente.objects.get(email=self.request.user.email)
        except Cliente.DoesNotExist:
            messages.error(self.request, 'Error: Cliente no encontrado.')
            return redirect('nucleo:login')
        
        # Crear negocio y asociarlo al cliente
        negocio = form.save(commit=False)
        negocio.cliente = cliente
        negocio.save()
        
        messages.success(self.request, f'Negocio "{negocio.nombre}" creado exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class CrearNegocioAjaxView(LoginRequiredMixin, View):
    """Vista AJAX para crear negocios desde el dashboard"""
    login_url = reverse_lazy('nucleo:login')
    
    def post(self, request):
        try:
            # Obtener cliente actual
            cliente = Cliente.objects.get(email=request.user.email)
        except Cliente.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Error: Cliente no encontrado.'
            })
        
        # Crear formulario con datos POST
        form = CrearNegocioForm(request.POST)
        
        if form.is_valid():
            # Crear negocio y asociarlo al cliente
            negocio = form.save(commit=False)
            negocio.cliente = cliente
            negocio.save()
            
            return JsonResponse({
                'success': True,
                'message': f'Negocio "{negocio.nombre}" creado exitosamente.',
                'negocio_id': str(negocio.id),
                'negocio_nombre': negocio.nombre
            })
        else:
            # Devolver errores del formulario
            return JsonResponse({
                'success': False,
                'message': 'Por favor corrige los errores en el formulario.',
                'errors': form.errors
            })


class PerfilClienteView(LoginRequiredMixin, TemplateView):
    """Vista para el perfil del cliente"""
    template_name = 'nucleo/perfil_cliente.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente
        try:
            cliente = Cliente.objects.get(email=self.request.user.email)
            context['cliente'] = cliente
        except Cliente.DoesNotExist:
            context['cliente'] = None
        
        return context


class DashboardNegocioView(LoginRequiredMixin, TemplateView):
    """Dashboard específico de un negocio"""
    template_name = 'nucleo/dashboard_negocio.html'
    login_url = reverse_lazy('nucleo:login')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener cliente actual
        try:
            cliente = Cliente.objects.get(email=self.request.user.email)
        except Cliente.DoesNotExist:
            raise Http404("Cliente no encontrado")
        
        # Obtener negocio específico y verificar que pertenece al cliente
        negocio_id = kwargs.get('negocio_id')
        negocio = get_object_or_404(
            Negocio, 
            id=negocio_id, 
            cliente=cliente,
            activo=True
        )
        
        context['cliente'] = cliente
        context['negocio'] = negocio
        
        # Importar modelos de las nuevas apps
        from apps.productos.models import CatalogoMaestro, ProductoMaestro
        from apps.ventas.models import ProductoNegocio, Venta
        from apps.inventario.models import StockProducto, AlertaInventario
        from django.utils import timezone
        from django.db.models import Count, Sum
        from datetime import date
        
        # Datos de productos y catálogos
        productos_negocio = ProductoNegocio.objects.filter(negocio=negocio, activo_en_negocio=True)
        alertas_activas = AlertaInventario.objects.filter(
            stock_producto__producto_negocio__negocio=negocio,
            activa=True
        )
        
        # Ventas de hoy
        hoy = timezone.now().date()
        ventas_hoy = Venta.objects.filter(
            negocio=negocio,
            fecha__date=hoy,
            estado='completada'
        )
        
        # Estadísticas del negocio
        context['estadisticas'] = {
            'productos_total': productos_negocio.count(),
            'productos_activos': productos_negocio.filter(visible_en_pos=True).count(),
            'ventas_hoy': ventas_hoy.count(),
            'ingresos_hoy': ventas_hoy.aggregate(total=Sum('total'))['total'] or 0,
            'alertas_inventario': alertas_activas.count(),
            'alertas_criticas': alertas_activas.filter(prioridad='critica').count(),
        }
        
        # Información de catálogos disponibles
        catalogos_disponibles = CatalogoMaestro.objects.filter(activo=True)
        productos_maestros_disponibles = ProductoMaestro.objects.filter(
            categoria_maestra__departamento_maestro__catalogo_maestro__in=catalogos_disponibles,
            activo=True
        ).count()
        
        context['catalogo_info'] = {
            'catalogos_disponibles': catalogos_disponibles,
            'productos_maestros_total': productos_maestros_disponibles,
            'productos_configurados': productos_negocio.count(),
        }
        
        # Alertas recientes para mostrar en dashboard
        context['alertas_recientes'] = alertas_activas.order_by('-fecha_creacion')[:5]
        
        # Agregar URLs necesarias para el template refactorizado
        from django.urls import reverse
        context['pos_url'] = reverse('ventas:pos', kwargs={'negocio_id': negocio.id})
        context['inventario_url'] = reverse('ventas:inventario', kwargs={'negocio_id': negocio.id})
        context['productos_url'] = reverse('ventas:productos_negocio_list', kwargs={'negocio_id': negocio.id})
        context['reportes_url'] = reverse('ventas:reportes_inventario', kwargs={'negocio_id': negocio.id})
        context['alertas_url'] = reverse('ventas:alertas_stock', kwargs={'negocio_id': negocio.id})
        context['ajustes_url'] = reverse('ventas:ajustes_inventario', kwargs={'negocio_id': negocio.id})
        
        # Contador de usuarios del negocio (por ahora simplificado)
        context['usuarios_negocio'] = 1
        
        return context
