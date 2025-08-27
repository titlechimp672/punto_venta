from django.core.management.base import BaseCommand
from apps.productos.models import CatalogoMaestro, DepartamentoMaestro, CategoriaMaestra, ProductoMaestro


class Command(BaseCommand):
    help = 'Poblar catálogo maestro con datos iniciales para el SaaS multi-tenant'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--flush',
            action='store_true',
            help='Eliminar todos los datos existentes antes de poblar',
        )
    
    def handle(self, *args, **options):
        if options['flush']:
            self.stdout.write('🗑️  Eliminando datos existentes...')
            ProductoMaestro.objects.all().delete()
            CategoriaMaestra.objects.all().delete()
            DepartamentoMaestro.objects.all().delete()
            CatalogoMaestro.objects.all().delete()
            self.stdout.write(self.style.WARNING('Datos eliminados'))
        
        self.stdout.write('🏪 Creando catálogos maestros...')
        self.crear_catalogos()
        
        self.stdout.write('📦 Creando departamentos...')
        self.crear_departamentos()
        
        self.stdout.write('📋 Creando categorías...')
        self.crear_categorias()
        
        self.stdout.write('🛍️  Creando productos maestros...')
        self.crear_productos()
        
        self.stdout.write(
            self.style.SUCCESS('✅ Catálogo maestro poblado exitosamente')
        )
        
        # Estadísticas
        total_catalogos = CatalogoMaestro.objects.count()
        total_departamentos = DepartamentoMaestro.objects.count()
        total_categorias = CategoriaMaestra.objects.count()
        total_productos = ProductoMaestro.objects.count()
        
        self.stdout.write(f"""
📊 ESTADÍSTICAS:
   • Catálogos: {total_catalogos}
   • Departamentos: {total_departamentos}
   • Categorías: {total_categorias}
   • Productos: {total_productos}
        """)
    
    def crear_catalogos(self):
        """Crear catálogos maestros por tipo de negocio"""
        catalogos = [
            {
                'nombre': 'Abarrotes',
                'codigo_catalogo': 'ABAR',
                'tipo_negocio': 'abarrotes',
                'descripcion': 'Catálogo completo para tiendas de abarrotes y conveniencia'
            },
            {
                'nombre': 'Ferretería',
                'codigo_catalogo': 'FERR',
                'tipo_negocio': 'ferreteria',
                'descripcion': 'Catálogo especializado para ferreterías y construcción'
            },
            {
                'nombre': 'Farmacia',
                'codigo_catalogo': 'FARM',
                'tipo_negocio': 'farmacia',
                'descripcion': 'Catálogo farmacéutico y productos de salud'
            },
        ]
        
        for cat_data in catalogos:
            catalogo, created = CatalogoMaestro.objects.get_or_create(
                codigo_catalogo=cat_data['codigo_catalogo'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'  ✓ {catalogo.nombre}')
    
    def crear_departamentos(self):
        """Crear departamentos por catálogo"""
        departamentos_data = {
            'ABAR': [
                {'nombre': 'Bebidas', 'codigo': 'BEB', 'orden': 1},
                {'nombre': 'Lácteos', 'codigo': 'LAC', 'orden': 2},
                {'nombre': 'Limpieza', 'codigo': 'LIM', 'orden': 3},
                {'nombre': 'Snacks', 'codigo': 'SNK', 'orden': 4},
                {'nombre': 'Enlatados', 'codigo': 'ENL', 'orden': 5},
            ],
            'FERR': [
                {'nombre': 'Herramientas', 'codigo': 'HER', 'orden': 1},
                {'nombre': 'Tornillería', 'codigo': 'TOR', 'orden': 2},
                {'nombre': 'Electricidad', 'codigo': 'ELE', 'orden': 3},
                {'nombre': 'Plomería', 'codigo': 'PLO', 'orden': 4},
            ],
            'FARM': [
                {'nombre': 'Medicamentos', 'codigo': 'MED', 'orden': 1},
                {'nombre': 'Higiene Personal', 'codigo': 'HIG', 'orden': 2},
                {'nombre': 'Vitaminas', 'codigo': 'VIT', 'orden': 3},
            ],
        }
        
        for codigo_catalogo, departamentos in departamentos_data.items():
            catalogo = CatalogoMaestro.objects.get(codigo_catalogo=codigo_catalogo)
            
            for dept_data in departamentos:
                departamento, created = DepartamentoMaestro.objects.get_or_create(
                    catalogo_maestro=catalogo,
                    codigo_departamento=dept_data['codigo'],
                    defaults={
                        'nombre': dept_data['nombre'],
                        'orden': dept_data['orden']
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ {catalogo.codigo_catalogo}-{departamento.codigo_departamento}: {departamento.nombre}')
    
    def crear_categorias(self):
        """Crear categorías por departamento"""
        categorias_data = {
            # Abarrotes - Bebidas
            'ABAR-BEB': [
                {'nombre': 'Refrescos', 'codigo': 'REF', 'orden': 1},
                {'nombre': 'Jugos', 'codigo': 'JUG', 'orden': 2},
                {'nombre': 'Agua', 'codigo': 'AGU', 'orden': 3},
                {'nombre': 'Cerveza', 'codigo': 'CER', 'orden': 4},
            ],
            # Abarrotes - Lácteos
            'ABAR-LAC': [
                {'nombre': 'Leches', 'codigo': 'LEC', 'orden': 1},
                {'nombre': 'Yogurt', 'codigo': 'YOG', 'orden': 2},
                {'nombre': 'Quesos', 'codigo': 'QUE', 'orden': 3},
            ],
            # Abarrotes - Limpieza
            'ABAR-LIM': [
                {'nombre': 'Detergentes', 'codigo': 'DET', 'orden': 1},
                {'nombre': 'Desinfectantes', 'codigo': 'DES', 'orden': 2},
                {'nombre': 'Papel Higiénico', 'codigo': 'PAP', 'orden': 3},
            ],
            # Ferretería - Herramientas
            'FERR-HER': [
                {'nombre': 'Manuales', 'codigo': 'MAN', 'orden': 1},
                {'nombre': 'Eléctricas', 'codigo': 'ELE', 'orden': 2},
            ],
            # Farmacia - Medicamentos
            'FARM-MED': [
                {'nombre': 'Analgésicos', 'codigo': 'ANA', 'orden': 1},
                {'nombre': 'Antibióticos', 'codigo': 'ANT', 'orden': 2},
            ],
        }
        
        for dept_codigo, categorias in categorias_data.items():
            catalogo_codigo, dept_codigo_short = dept_codigo.split('-')
            departamento = DepartamentoMaestro.objects.get(
                catalogo_maestro__codigo_catalogo=catalogo_codigo,
                codigo_departamento=dept_codigo_short
            )
            
            for cat_data in categorias:
                categoria, created = CategoriaMaestra.objects.get_or_create(
                    departamento_maestro=departamento,
                    codigo_categoria=cat_data['codigo'],
                    defaults={
                        'nombre': cat_data['nombre'],
                        'orden': cat_data['orden']
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ {categoria.codigo_completo}: {categoria.nombre}')
    
    def crear_productos(self):
        """Crear productos maestros de ejemplo"""
        productos_data = [
            # Abarrotes - Bebidas - Refrescos
            {
                'categoria': 'ABAR-BEB-REF',
                'codigo_global': 'ABAR-BEB-REF-COCA-600',
                'codigo_barras': '7501055302642',
                'nombre_comercial': 'Coca-Cola 600ml',
                'marca': 'Coca-Cola',
                'contenido': 600,
                'unidad_contenido': 'ml',
                'es_perecedero': False,
            },
            {
                'categoria': 'ABAR-BEB-REF',
                'codigo_global': 'ABAR-BEB-REF-PEPS-600',
                'codigo_barras': '7501055302643',
                'nombre_comercial': 'Pepsi 600ml',
                'marca': 'Pepsi',
                'contenido': 600,
                'unidad_contenido': 'ml',
                'es_perecedero': False,
            },
            # Abarrotes - Bebidas - Agua
            {
                'categoria': 'ABAR-BEB-AGU',
                'codigo_global': 'ABAR-BEB-AGU-BONA-1L',
                'codigo_barras': '7501055302644',
                'nombre_comercial': 'Bonafont 1L',
                'marca': 'Bonafont',
                'contenido': 1,
                'unidad_contenido': 'L',
                'es_perecedero': False,
            },
            # Abarrotes - Lácteos - Leches
            {
                'categoria': 'ABAR-LAC-LEC',
                'codigo_global': 'ABAR-LAC-LEC-LALA-1L',
                'codigo_barras': '7501055302645',
                'nombre_comercial': 'Leche Lala 1L',
                'marca': 'Lala',
                'contenido': 1,
                'unidad_contenido': 'L',
                'es_perecedero': True,
            },
            # Abarrotes - Limpieza - Detergentes
            {
                'categoria': 'ABAR-LIM-DET',
                'codigo_global': 'ABAR-LIM-DET-ARIEL-1KG',
                'codigo_barras': '7501055302646',
                'nombre_comercial': 'Ariel Detergente 1kg',
                'marca': 'Ariel',
                'contenido': 1,
                'unidad_contenido': 'kg',
                'es_perecedero': False,
            },
            # Ferretería - Herramientas - Manuales
            {
                'categoria': 'FERR-HER-MAN',
                'codigo_global': 'FERR-HER-MAN-MART-16OZ',
                'codigo_barras': '7501055302647',
                'nombre_comercial': 'Martillo 16oz',
                'marca': 'Stanley',
                'contenido': 16,
                'unidad_contenido': 'oz',
                'es_perecedero': False,
            },
        ]
        
        for prod_data in productos_data:
            # Buscar la categoría
            cat_parts = prod_data['categoria'].split('-')
            categoria = CategoriaMaestra.objects.get(
                departamento_maestro__catalogo_maestro__codigo_catalogo=cat_parts[0],
                departamento_maestro__codigo_departamento=cat_parts[1],
                codigo_categoria=cat_parts[2]
            )
            
            # Crear producto
            producto, created = ProductoMaestro.objects.get_or_create(
                codigo_global=prod_data['codigo_global'],
                defaults={
                    'categoria_maestra': categoria,
                    'codigo_barras': prod_data['codigo_barras'],
                    'nombre_comercial': prod_data['nombre_comercial'],
                    'marca': prod_data['marca'],
                    'contenido': prod_data['contenido'],
                    'unidad_contenido': prod_data['unidad_contenido'],
                    'es_perecedero': prod_data['es_perecedero'],
                }
            )
            
            if created:
                self.stdout.write(f'  ✓ {producto.codigo_global}: {producto.nombre_comercial}')