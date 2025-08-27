from django.core.management.base import BaseCommand
from apps.nucleo.models import TipoNegocio, PlanSuscripcion, RolOperativo


class Command(BaseCommand):
    help = 'Poblar datos iniciales del sistema (tipos de negocio, planes, roles)'
    
    def handle(self, *args, **options):
        self.stdout.write('Poblando datos iniciales...')
        
        # Crear tipos de negocio
        tipos_negocio = [
            {
                'codigo': 'abarrotes',
                'nombre': 'Abarrotes',
                'descripcion': 'Tienda de productos básicos y comestibles',
                'configuracion_default': {
                    'maneja_pesaje': True,
                    'permite_credito': True,
                    'iva_incluido': True
                }
            },
            {
                'codigo': 'farmacia',
                'nombre': 'Farmacia',
                'descripcion': 'Establecimiento farmacéutico y medicamentos',
                'configuracion_default': {
                    'maneja_pesaje': False,
                    'permite_credito': False,
                    'iva_incluido': True,
                    'requiere_receta': True
                }
            },
            {
                'codigo': 'ferreteria',
                'nombre': 'Ferretería',
                'descripcion': 'Herramientas y materiales de construcción',
                'configuracion_default': {
                    'maneja_pesaje': True,
                    'permite_credito': True,
                    'iva_incluido': True
                }
            },
            {
                'codigo': 'papeleria',
                'nombre': 'Papelería',
                'descripcion': 'Artículos de oficina y escolares',
                'configuracion_default': {
                    'maneja_pesaje': False,
                    'permite_credito': True,
                    'iva_incluido': True
                }
            },
            {
                'codigo': 'carniceria',
                'nombre': 'Carnicería',
                'descripcion': 'Productos cárnicos y embutidos',
                'configuracion_default': {
                    'maneja_pesaje': True,
                    'permite_credito': True,
                    'iva_incluido': True,
                    'perecedero': True
                }
            },
            {
                'codigo': 'panaderia',
                'nombre': 'Panadería',
                'descripcion': 'Pan y productos de panadería',
                'configuracion_default': {
                    'maneja_pesaje': True,
                    'permite_credito': True,
                    'iva_incluido': True,
                    'perecedero': True
                }
            },
            {
                'codigo': 'general',
                'nombre': 'Tienda General',
                'descripcion': 'Tienda de productos diversos',
                'configuracion_default': {
                    'maneja_pesaje': False,
                    'permite_credito': True,
                    'iva_incluido': True
                }
            }
        ]
        
        for tipo_data in tipos_negocio:
            tipo, created = TipoNegocio.objects.get_or_create(
                codigo=tipo_data['codigo'],
                defaults={
                    'nombre': tipo_data['nombre'],
                    'descripcion': tipo_data['descripcion'],
                    'configuracion_default': tipo_data['configuracion_default']
                }
            )
            if created:
                self.stdout.write(f'✓ Creado tipo de negocio: {tipo.nombre}')
            else:
                self.stdout.write(f'- Ya existe tipo de negocio: {tipo.nombre}')
        
        # Crear planes de suscripción
        planes = [
            {
                'codigo': 'gratuito',
                'nombre': 'Plan Gratuito',
                'descripcion': 'Plan gratuito con funcionalidades básicas',
                'precio_mensual': 0.00,
                'precio_anual': 0.00,
                'max_usuarios': 1,
                'max_negocios': 1,
                'caracteristicas': [
                    'Hasta 50 productos',
                    'POS básico',
                    'Soporte por email',
                    'Reportes básicos'
                ]
            },
            {
                'codigo': 'basico',
                'nombre': 'Plan Básico',
                'descripcion': 'Plan básico para pequeños negocios',
                'precio_mensual': 299.00,
                'precio_anual': 2990.00,
                'max_usuarios': 3,
                'max_negocios': 1,
                'caracteristicas': [
                    'Hasta 500 productos',
                    'Inventario completo',
                    'Gestión de clientes',
                    'Reportes básicos',
                    'Soporte telefónico'
                ]
            },
            {
                'codigo': 'profesional',
                'nombre': 'Plan Profesional',
                'descripcion': 'Plan profesional para negocios en crecimiento',
                'precio_mensual': 599.00,
                'precio_anual': 5990.00,
                'max_usuarios': 10,
                'max_negocios': 3,
                'caracteristicas': [
                    'Productos ilimitados',
                    'Todas las funciones',
                    'Reportes avanzados',
                    'Múltiples negocios',
                    'Soporte prioritario'
                ]
            },
            {
                'codigo': 'empresarial',
                'nombre': 'Plan Empresarial',
                'descripcion': 'Plan empresarial para grandes operaciones',
                'precio_mensual': 1499.00,
                'precio_anual': 14990.00,
                'max_usuarios': 9999,
                'max_negocios': 9999,
                'caracteristicas': [
                    'Todo ilimitado',
                    'API access',
                    'Integración personalizada',
                    'Soporte 24/7',
                    'Account manager'
                ]
            }
        ]
        
        for plan_data in planes:
            plan, created = PlanSuscripcion.objects.get_or_create(
                codigo=plan_data['codigo'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(f'✓ Creado plan: {plan.nombre}')
            else:
                self.stdout.write(f'- Ya existe plan: {plan.nombre}')
        
        # Crear roles operativos
        roles = [
            {
                'codigo': 'administrador',
                'nombre': 'Administrador',
                'descripcion': 'Acceso completo al sistema del negocio',
                'permisos_ventas': ['ver', 'crear', 'editar', 'eliminar', 'corte_caja'],
                'permisos_productos': ['ver', 'crear', 'editar', 'eliminar'],
                'permisos_inventario': ['ver', 'crear', 'editar', 'eliminar', 'ajustes'],
                'permisos_proveedores': ['ver', 'crear', 'editar', 'eliminar'],
                'permisos_clientes': ['ver', 'crear', 'editar', 'eliminar'],
                'permisos_panel_control': ['ver', 'configurar'],
                'permisos_nucleo': ['ver', 'configurar', 'usuarios']
            },
            {
                'codigo': 'cajero',
                'nombre': 'Cajero',
                'descripcion': 'Operador del punto de venta',
                'permisos_ventas': ['ver', 'crear'],
                'permisos_productos': ['ver'],
                'permisos_inventario': ['ver'],
                'permisos_proveedores': [],
                'permisos_clientes': ['ver', 'crear'],
                'permisos_panel_control': [],
                'permisos_nucleo': []
            },
            {
                'codigo': 'encargado_inventario',
                'nombre': 'Encargado de Inventario',
                'descripcion': 'Gestión de inventario y productos',
                'permisos_ventas': ['ver'],
                'permisos_productos': ['ver', 'crear', 'editar'],
                'permisos_inventario': ['ver', 'crear', 'editar', 'ajustes'],
                'permisos_proveedores': ['ver', 'crear', 'editar'],
                'permisos_clientes': ['ver'],
                'permisos_panel_control': ['ver'],
                'permisos_nucleo': []
            },
            {
                'codigo': 'encargado_general',
                'nombre': 'Encargado General',
                'descripcion': 'Supervisor general con permisos amplios',
                'permisos_ventas': ['ver', 'crear', 'corte_caja'],
                'permisos_productos': ['ver', 'crear', 'editar'],
                'permisos_inventario': ['ver', 'crear', 'editar'],
                'permisos_proveedores': ['ver', 'crear'],
                'permisos_clientes': ['ver', 'crear', 'editar'],
                'permisos_panel_control': ['ver'],
                'permisos_nucleo': []
            }
        ]
        
        for rol_data in roles:
            rol, created = RolOperativo.objects.get_or_create(
                codigo=rol_data['codigo'],
                defaults=rol_data
            )
            if created:
                self.stdout.write(f'✓ Creado rol: {rol.nombre}')
            else:
                self.stdout.write(f'- Ya existe rol: {rol.nombre}')
        
        self.stdout.write(self.style.SUCCESS('¡Datos iniciales poblados exitosamente!'))