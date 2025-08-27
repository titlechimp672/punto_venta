#!/usr/bin/env python3
"""
Script para crear 90 productos maestros:
- 30 de abarrotes (incluyendo productos a granel)
- 30 de farmacia
- 30 de ferretería
"""

import os
import sys
import django
from decimal import Decimal

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'punto_venta.settings')
django.setup()

from apps.productos.models import CatalogoMaestro, DepartamentoMaestro, CategoriaMaestra, ProductoMaestro

def crear_catalogos_base():
    """Crear catálogos, departamentos y categorías base si no existen"""
    
    # 1. ABARROTES
    catalogo_abar, _ = CatalogoMaestro.objects.get_or_create(
        codigo_catalogo='ABAR',
        defaults={
            'nombre': 'Abarrotes y Consumo',
            'descripcion': 'Productos de consumo básico, alimentos y bebidas'
        }
    )
    
    # Departamentos de Abarrotes
    depto_alimentos, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='ALIM',
        catalogo_maestro=catalogo_abar,
        defaults={'nombre': 'Alimentos', 'descripcion': 'Productos alimenticios'}
    )
    
    depto_bebidas, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='BEB',
        catalogo_maestro=catalogo_abar,
        defaults={'nombre': 'Bebidas', 'descripcion': 'Bebidas y líquidos'}
    )
    
    depto_limpieza, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='LIMP',
        catalogo_maestro=catalogo_abar,
        defaults={'nombre': 'Limpieza', 'descripcion': 'Productos de limpieza'}
    )
    
    # 2. FARMACIA
    catalogo_farm, _ = CatalogoMaestro.objects.get_or_create(
        codigo_catalogo='FARM',
        defaults={
            'nombre': 'Farmacia y Salud',
            'descripcion': 'Medicamentos y productos de salud'
        }
    )
    
    # Departamentos de Farmacia
    depto_medicamentos, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='MED',
        catalogo_maestro=catalogo_farm,
        defaults={'nombre': 'Medicamentos', 'descripcion': 'Medicamentos y fármacos'}
    )
    
    depto_cuidado, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='CUID',
        catalogo_maestro=catalogo_farm,
        defaults={'nombre': 'Cuidado Personal', 'descripcion': 'Productos de cuidado e higiene'}
    )
    
    # 3. FERRETERÍA
    catalogo_ferr, _ = CatalogoMaestro.objects.get_or_create(
        codigo_catalogo='FERR',
        defaults={
            'nombre': 'Ferretería y Construcción',
            'descripcion': 'Herramientas y materiales de construcción'
        }
    )
    
    # Departamentos de Ferretería
    depto_herramientas, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='HERR',
        catalogo_maestro=catalogo_ferr,
        defaults={'nombre': 'Herramientas', 'descripcion': 'Herramientas y equipos'}
    )
    
    depto_materiales, _ = DepartamentoMaestro.objects.get_or_create(
        codigo_departamento='MAT',
        catalogo_maestro=catalogo_ferr,
        defaults={'nombre': 'Materiales', 'descripcion': 'Materiales de construcción'}
    )
    
    # Crear categorías para cada departamento
    crear_categorias(depto_alimentos, depto_bebidas, depto_limpieza, 
                    depto_medicamentos, depto_cuidado,
                    depto_herramientas, depto_materiales)

def crear_categorias(depto_alimentos, depto_bebidas, depto_limpieza,
                    depto_medicamentos, depto_cuidado, 
                    depto_herramientas, depto_materiales):
    """Crear categorías para cada departamento"""
    
    # Categorías ABARROTES - Alimentos
    categorias_alimentos = [
        ('LACT', 'Lácteos'),
        ('CARN', 'Carnes y Embutidos'),
        ('GRAN', 'Granos y Cereales'),
        ('CONS', 'Conservas'),
        ('DULC', 'Dulces y Snacks'),
    ]
    
    for codigo, nombre in categorias_alimentos:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_alimentos,
            defaults={'nombre': nombre}
        )
    
    # Categorías ABARROTES - Bebidas
    categorias_bebidas = [
        ('REF', 'Refrescos'),
        ('AGUA', 'Agua'),
        ('JUG', 'Jugos'),
        ('ALC', 'Bebidas Alcohólicas'),
    ]
    
    for codigo, nombre in categorias_bebidas:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_bebidas,
            defaults={'nombre': nombre}
        )
    
    # Categorías ABARROTES - Limpieza
    categorias_limpieza = [
        ('DETG', 'Detergentes'),
        ('DESF', 'Desinfectantes'),
        ('PAPEL', 'Papel Higiénico'),
    ]
    
    for codigo, nombre in categorias_limpieza:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_limpieza,
            defaults={'nombre': nombre}
        )
    
    # Categorías FARMACIA - Medicamentos
    categorias_medicamentos = [
        ('ANAL', 'Analgésicos'),
        ('ANTIB', 'Antibióticos'),
        ('VITAM', 'Vitaminas'),
        ('ANTAC', 'Antiácidos'),
    ]
    
    for codigo, nombre in categorias_medicamentos:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_medicamentos,
            defaults={'nombre': nombre}
        )
    
    # Categorías FARMACIA - Cuidado Personal
    categorias_cuidado = [
        ('DENTAL', 'Cuidado Dental'),
        ('CABELLO', 'Cuidado Cabello'),
        ('PIEL', 'Cuidado de la Piel'),
    ]
    
    for codigo, nombre in categorias_cuidado:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_cuidado,
            defaults={'nombre': nombre}
        )
    
    # Categorías FERRETERÍA - Herramientas
    categorias_herramientas = [
        ('ELEC', 'Herramientas Eléctricas'),
        ('MAN', 'Herramientas Manuales'),
        ('MED', 'Instrumentos de Medición'),
    ]
    
    for codigo, nombre in categorias_herramientas:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_herramientas,
            defaults={'nombre': nombre}
        )
    
    # Categorías FERRETERÍA - Materiales
    categorias_materiales = [
        ('TORN', 'Tornillería'),
        ('TUB', 'Tubería'),
        ('ELECMAT', 'Material Eléctrico'),
        ('PINT', 'Pinturas'),
    ]
    
    for codigo, nombre in categorias_materiales:
        CategoriaMaestra.objects.get_or_create(
            codigo_categoria=codigo,
            departamento_maestro=depto_materiales,
            defaults={'nombre': nombre}
        )

def crear_productos_abarrotes():
    """Crear 30 productos de abarrotes (incluyendo a granel)"""
    productos = []
    
    # LÁCTEOS (5 productos)
    cat_lacteos = CategoriaMaestra.objects.get(codigo_categoria='LACT')
    productos.extend([
        {
            'categoria': cat_lacteos,
            'codigo': 'ABAR-ALIM-LACT-LECHE-1L',
            'nombre': 'Leche Entera 1 Litro',
            'unidad': 'l',
            'contenido': Decimal('1.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7501234567890',
            'marca': 'Lala',
            'es_perecedero': True,
        },
        {
            'categoria': cat_lacteos,
            'codigo': 'ABAR-ALIM-LACT-YOGUR-1KG',
            'nombre': 'Yogurt Natural 1kg',
            'unidad': 'kg',
            'contenido': Decimal('1.000'),
            'unidad_contenido': 'kg',
            'codigo_barras': '7501234567891',
            'marca': 'Danone',
            'es_perecedero': True,
        },
        {
            'categoria': cat_lacteos,
            'codigo': 'ABAR-ALIM-LACT-QUESO-500G',
            'nombre': 'Queso Oaxaca 500g',
            'unidad': 'kg',
            'contenido': Decimal('0.500'),
            'unidad_contenido': 'kg',
            'codigo_barras': '7501234567892',
            'marca': 'El Mexicano',
            'es_perecedero': True,
        },
        {
            'categoria': cat_lacteos,
            'codigo': 'ABAR-ALIM-LACT-CREMA-200ML',
            'nombre': 'Crema para Batir 200ml',
            'unidad': 'ml',
            'contenido': Decimal('200.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7501234567893',
            'marca': 'Nestlé',
            'es_perecedero': True,
        },
        {
            'categoria': cat_lacteos,
            'codigo': 'ABAR-ALIM-LACT-MANTEQUILLA-90G',
            'nombre': 'Mantequilla sin Sal 90g',
            'unidad': 'g',
            'contenido': Decimal('90.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567894',
            'marca': 'Gloria',
            'es_perecedero': True,
        },
    ])
    
    # CARNES (5 productos)
    cat_carnes = CategoriaMaestra.objects.get(codigo_categoria='CARN')
    productos.extend([
        {
            'categoria': cat_carnes,
            'codigo': 'ABAR-ALIM-CARN-POLLO-KG',
            'nombre': 'Pollo Entero',
            'unidad': 'kg',
            'codigo_barras': '7501234567895',
            'es_perecedero': True,
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_carnes,
            'codigo': 'ABAR-ALIM-CARN-CARNE-KG',
            'nombre': 'Carne de Res Molida',
            'unidad': 'kg',
            'codigo_barras': '7501234567896',
            'es_perecedero': True,
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_carnes,
            'codigo': 'ABAR-ALIM-CARN-JAMON-250G',
            'nombre': 'Jamón de Pavo 250g',
            'unidad': 'g',
            'contenido': Decimal('250.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567897',
            'marca': 'FUD',
            'es_perecedero': True,
        },
        {
            'categoria': cat_carnes,
            'codigo': 'ABAR-ALIM-CARN-SALCHICHA-500G',
            'nombre': 'Salchichas Viena 500g',
            'unidad': 'g',
            'contenido': Decimal('500.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567898',
            'marca': 'Sabori',
            'es_perecedero': True,
        },
        {
            'categoria': cat_carnes,
            'codigo': 'ABAR-ALIM-CARN-CHORIZO-200G',
            'nombre': 'Chorizo Español 200g',
            'unidad': 'g',
            'contenido': Decimal('200.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567899',
            'marca': 'La Española',
            'es_perecedero': True,
        },
    ])
    
    # GRANOS Y CEREALES (6 productos - muchos a granel)
    cat_granos = CategoriaMaestra.objects.get(codigo_categoria='GRAN')
    productos.extend([
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-ARROZ-KG',
            'nombre': 'Arroz Blanco',
            'unidad': 'kg',
            'codigo_barras': '7501234567900',
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-FRIJOL-KG',
            'nombre': 'Frijol Negro',
            'unidad': 'kg',
            'codigo_barras': '7501234567901',
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-LENTEJA-KG',
            'nombre': 'Lentejas',
            'unidad': 'kg',
            'codigo_barras': '7501234567902',
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-AVENA-500G',
            'nombre': 'Avena en Hojuelas 500g',
            'unidad': 'g',
            'contenido': Decimal('500.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567903',
            'marca': 'Quaker',
        },
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-QUINOA-KG',
            'nombre': 'Quinoa',
            'unidad': 'kg',
            'codigo_barras': '7501234567904',
            'requiere_pesaje': True,  # PRODUCTO A GRANEL
        },
        {
            'categoria': cat_granos,
            'codigo': 'ABAR-ALIM-GRAN-PASTA-500G',
            'nombre': 'Pasta Espagueti 500g',
            'unidad': 'g',
            'contenido': Decimal('500.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567905',
            'marca': 'Barilla',
        },
    ])
    
    # CONSERVAS (4 productos)
    cat_conservas = CategoriaMaestra.objects.get(codigo_categoria='CONS')
    productos.extend([
        {
            'categoria': cat_conservas,
            'codigo': 'ABAR-ALIM-CONS-ATUN-140G',
            'nombre': 'Atún en Agua 140g',
            'unidad': 'lata',
            'contenido': Decimal('140.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567906',
            'marca': 'Dolores',
        },
        {
            'categoria': cat_conservas,
            'codigo': 'ABAR-ALIM-CONS-FRIJOLES-560G',
            'nombre': 'Frijoles Refritos 560g',
            'unidad': 'lata',
            'contenido': Decimal('560.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567907',
            'marca': 'La Costeña',
        },
        {
            'categoria': cat_conservas,
            'codigo': 'ABAR-ALIM-CONS-CHILES-380G',
            'nombre': 'Chiles Jalapeños 380g',
            'unidad': 'frasco',
            'contenido': Decimal('380.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567908',
            'marca': 'La Costeña',
        },
        {
            'categoria': cat_conservas,
            'codigo': 'ABAR-ALIM-CONS-SALSA-250G',
            'nombre': 'Salsa de Tomate 250g',
            'unidad': 'frasco',
            'contenido': Decimal('250.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567909',
            'marca': 'Del Monte',
        },
    ])
    
    # DULCES Y SNACKS (4 productos)
    cat_dulces = CategoriaMaestra.objects.get(codigo_categoria='DULC')
    productos.extend([
        {
            'categoria': cat_dulces,
            'codigo': 'ABAR-ALIM-DULC-CHOCOLATE-100G',
            'nombre': 'Chocolate con Leche 100g',
            'unidad': 'pieza',
            'contenido': Decimal('100.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567910',
            'marca': 'Carlos V',
        },
        {
            'categoria': cat_dulces,
            'codigo': 'ABAR-ALIM-DULC-PAPAS-150G',
            'nombre': 'Papas Fritas 150g',
            'unidad': 'bolsa',
            'contenido': Decimal('150.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567911',
            'marca': 'Sabritas',
        },
        {
            'categoria': cat_dulces,
            'codigo': 'ABAR-ALIM-DULC-GALLETAS-300G',
            'nombre': 'Galletas de Chocolate 300g',
            'unidad': 'paquete',
            'contenido': Decimal('300.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7501234567912',
            'marca': 'Gamesa',
        },
        {
            'categoria': cat_dulces,
            'codigo': 'ABAR-ALIM-DULC-CHICLES-50U',
            'nombre': 'Chicles Surtidos 50 piezas',
            'unidad': 'caja',
            'contenido': Decimal('50.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7501234567913',
            'marca': 'Trident',
        },
    ])
    
    # BEBIDAS (6 productos)
    cat_refrescos = CategoriaMaestra.objects.get(codigo_categoria='REF')
    cat_agua = CategoriaMaestra.objects.get(codigo_categoria='AGUA')
    cat_jugos = CategoriaMaestra.objects.get(codigo_categoria='JUG')
    
    productos.extend([
        {
            'categoria': cat_refrescos,
            'codigo': 'ABAR-BEB-REF-COCA-600ML',
            'nombre': 'Coca-Cola 600ml',
            'unidad': 'botella',
            'contenido': Decimal('600.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7501234567914',
            'marca': 'Coca-Cola',
        },
        {
            'categoria': cat_refrescos,
            'codigo': 'ABAR-BEB-REF-PEPSI-2L',
            'nombre': 'Pepsi Cola 2 Litros',
            'unidad': 'botella',
            'contenido': Decimal('2.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7501234567915',
            'marca': 'Pepsi',
        },
        {
            'categoria': cat_agua,
            'codigo': 'ABAR-BEB-AGUA-BONAFONT-1L',
            'nombre': 'Agua Natural 1 Litro',
            'unidad': 'botella',
            'contenido': Decimal('1.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7501234567916',
            'marca': 'Bonafont',
        },
        {
            'categoria': cat_agua,
            'codigo': 'ABAR-BEB-AGUA-GARRAFON-20L',
            'nombre': 'Agua Purificada Garrafón 20L',
            'unidad': 'garrafón',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7501234567917',
            'marca': 'Ciel',
        },
        {
            'categoria': cat_jugos,
            'codigo': 'ABAR-BEB-JUG-NARANJA-1L',
            'nombre': 'Jugo de Naranja 1L',
            'unidad': 'l',
            'contenido': Decimal('1.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7501234567918',
            'marca': 'Del Valle',
        },
        {
            'categoria': cat_jugos,
            'codigo': 'ABAR-BEB-JUG-MANZANA-250ML',
            'nombre': 'Jugo de Manzana 250ml',
            'unidad': 'ml',
            'contenido': Decimal('250.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7501234567919',
            'marca': 'Jumex',
        },
    ])
    
    return productos

def crear_productos_farmacia():
    """Crear 30 productos de farmacia"""
    productos = []
    
    # ANALGÉSICOS (8 productos)
    cat_anal = CategoriaMaestra.objects.get(codigo_categoria='ANAL')
    productos.extend([
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-PARACETAMOL-500MG',
            'nombre': 'Paracetamol 500mg (20 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567890',
            'marca': 'Tempra',
            'iva_porcentaje': Decimal('0.00'),  # Medicamentos exentos
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-IBUPROFENO-400MG',
            'nombre': 'Ibuprofeno 400mg (10 cápsulas)',
            'unidad': 'caja',
            'contenido': Decimal('10.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567891',
            'marca': 'Advil',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-ASPIRINA-100MG',
            'nombre': 'Aspirina 100mg (30 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('30.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567892',
            'marca': 'Bayer',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-NAPROXENO-250MG',
            'nombre': 'Naproxeno 250mg (20 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567893',
            'marca': 'Flanax',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-KETOROLACO-10MG',
            'nombre': 'Ketorolaco 10mg (6 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('6.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567894',
            'marca': 'Dolac',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-ACETAMINOFEN-JARABE',
            'nombre': 'Acetaminofén Jarabe Infantil 120ml',
            'unidad': 'frasco',
            'contenido': Decimal('120.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567895',
            'marca': 'Tylenol',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-DICLOFENACO-GEL',
            'nombre': 'Diclofenaco Gel 30g',
            'unidad': 'tubo',
            'contenido': Decimal('30.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7502234567896',
            'marca': 'Voltaren',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_anal,
            'codigo': 'FARM-MED-ANAL-METAMIZOL-500MG',
            'nombre': 'Metamizol 500mg (10 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('10.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567897',
            'marca': 'Neo-Melubrina',
            'iva_porcentaje': Decimal('0.00'),
        },
    ])
    
    # ANTIBIÓTICOS (6 productos)
    cat_antib = CategoriaMaestra.objects.get(codigo_categoria='ANTIB')
    productos.extend([
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-AMOXICILINA-500MG',
            'nombre': 'Amoxicilina 500mg (21 cápsulas)',
            'unidad': 'caja',
            'contenido': Decimal('21.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567898',
            'marca': 'Amoxil',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-AMPICILINA-250MG',
            'nombre': 'Ampicilina 250mg (28 cápsulas)',
            'unidad': 'caja',
            'contenido': Decimal('28.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567899',
            'marca': 'Pentrexyl',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-CEFALEXINA-500MG',
            'nombre': 'Cefalexina 500mg (21 cápsulas)',
            'unidad': 'caja',
            'contenido': Decimal('21.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567900',
            'marca': 'Keflex',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-AZITROMICINA-500MG',
            'nombre': 'Azitromicina 500mg (3 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('3.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567901',
            'marca': 'Zitromax',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-CLINDAMICINA-300MG',
            'nombre': 'Clindamicina 300mg (16 cápsulas)',
            'unidad': 'caja',
            'contenido': Decimal('16.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567902',
            'marca': 'Dalacin',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antib,
            'codigo': 'FARM-MED-ANTIB-TRIMETOPRIM-SULFA',
            'nombre': 'Trimetoprim + Sulfametoxazol (20 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567903',
            'marca': 'Bactrim',
            'iva_porcentaje': Decimal('0.00'),
        },
    ])
    
    # VITAMINAS (6 productos)
    cat_vitam = CategoriaMaestra.objects.get(codigo_categoria='VITAM')
    productos.extend([
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-VITAMINA-C-1G',
            'nombre': 'Vitamina C 1g (30 tabletas)',
            'unidad': 'frasco',
            'contenido': Decimal('30.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567904',
            'marca': 'Redoxon',
        },
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-MULTIVITAMINICO',
            'nombre': 'Multivitamínico (60 tabletas)',
            'unidad': 'frasco',
            'contenido': Decimal('60.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567905',
            'marca': 'Centrum',
        },
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-VITAMINA-D3',
            'nombre': 'Vitamina D3 2000 UI (90 cápsulas)',
            'unidad': 'frasco',
            'contenido': Decimal('90.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567906',
            'marca': 'Nature Made',
        },
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-CALCIO-MAGNESIO',
            'nombre': 'Calcio + Magnesio (100 tabletas)',
            'unidad': 'frasco',
            'contenido': Decimal('100.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567907',
            'marca': 'GNC',
        },
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-OMEGA-3',
            'nombre': 'Omega 3 1000mg (60 cápsulas)',
            'unidad': 'frasco',
            'contenido': Decimal('60.000'),
            'unidad_contenido': 'caps',
            'codigo_barras': '7502234567908',
            'marca': 'Nordic Naturals',
        },
        {
            'categoria': cat_vitam,
            'codigo': 'FARM-MED-VITAM-HIERRO-FOLICO',
            'nombre': 'Hierro + Ácido Fólico (30 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('30.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567909',
            'marca': 'Ferranina',
        },
    ])
    
    # ANTIÁCIDOS (4 productos)
    cat_antac = CategoriaMaestra.objects.get(codigo_categoria='ANTAC')
    productos.extend([
        {
            'categoria': cat_antac,
            'codigo': 'FARM-MED-ANTAC-ALKA-SELTZER',
            'nombre': 'Alka-Seltzer (12 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('12.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567910',
            'marca': 'Alka-Seltzer',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antac,
            'codigo': 'FARM-MED-ANTAC-MELOX-PLUS',
            'nombre': 'Melox Plus (20 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567911',
            'marca': 'Melox',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antac,
            'codigo': 'FARM-MED-ANTAC-PEPTO-BISMOL',
            'nombre': 'Pepto Bismol 240ml',
            'unidad': 'frasco',
            'contenido': Decimal('240.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567912',
            'marca': 'Pepto Bismol',
            'iva_porcentaje': Decimal('0.00'),
        },
        {
            'categoria': cat_antac,
            'codigo': 'FARM-MED-ANTAC-RANITIDINA-150MG',
            'nombre': 'Ranitidina 150mg (20 tabletas)',
            'unidad': 'caja',
            'contenido': Decimal('20.000'),
            'unidad_contenido': 'tabs',
            'codigo_barras': '7502234567913',
            'marca': 'Zantac',
            'iva_porcentaje': Decimal('0.00'),
        },
    ])
    
    # CUIDADO PERSONAL (6 productos)
    cat_dental = CategoriaMaestra.objects.get(codigo_categoria='DENTAL')
    cat_cabello = CategoriaMaestra.objects.get(codigo_categoria='CABELLO')
    cat_piel = CategoriaMaestra.objects.get(codigo_categoria='PIEL')
    
    productos.extend([
        {
            'categoria': cat_dental,
            'codigo': 'FARM-CUID-DENTAL-PASTA-COLGATE',
            'nombre': 'Pasta Dental Colgate Total 150g',
            'unidad': 'tubo',
            'contenido': Decimal('150.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7502234567914',
            'marca': 'Colgate',
        },
        {
            'categoria': cat_dental,
            'codigo': 'FARM-CUID-DENTAL-ENJUAGUE-LISTERINE',
            'nombre': 'Enjuague Bucal Listerine 500ml',
            'unidad': 'frasco',
            'contenido': Decimal('500.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567915',
            'marca': 'Listerine',
        },
        {
            'categoria': cat_cabello,
            'codigo': 'FARM-CUID-CABELLO-SHAMPOO-HERBAL',
            'nombre': 'Shampoo Herbal Essences 400ml',
            'unidad': 'frasco',
            'contenido': Decimal('400.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567916',
            'marca': 'Herbal Essences',
        },
        {
            'categoria': cat_cabello,
            'codigo': 'FARM-CUID-CABELLO-ACONDICIONADOR',
            'nombre': 'Acondicionador Pantene 400ml',
            'unidad': 'frasco',
            'contenido': Decimal('400.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567917',
            'marca': 'Pantene',
        },
        {
            'categoria': cat_piel,
            'codigo': 'FARM-CUID-PIEL-JABON-DOVE',
            'nombre': 'Jabón Dove Original 90g',
            'unidad': 'barra',
            'contenido': Decimal('90.000'),
            'unidad_contenido': 'g',
            'codigo_barras': '7502234567918',
            'marca': 'Dove',
        },
        {
            'categoria': cat_piel,
            'codigo': 'FARM-CUID-PIEL-CREMA-NIVEA',
            'nombre': 'Crema Nivea Cuidado Intensivo 200ml',
            'unidad': 'frasco',
            'contenido': Decimal('200.000'),
            'unidad_contenido': 'ml',
            'codigo_barras': '7502234567919',
            'marca': 'Nivea',
        },
    ])
    
    return productos

def crear_productos_ferreteria():
    """Crear 30 productos de ferretería"""
    productos = []
    
    # HERRAMIENTAS ELÉCTRICAS (10 productos)
    cat_elec = CategoriaMaestra.objects.get(codigo_categoria='ELEC')
    productos.extend([
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-TALADRO-BLACK-DECKER',
            'nombre': 'Taladro Percutor 13mm 650W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567890',
            'marca': 'Black & Decker',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-SIERRA-CIRCULAR',
            'nombre': 'Sierra Circular 7 1/4" 1400W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567891',
            'marca': 'DeWalt',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-AMOLADORA-BOSCH',
            'nombre': 'Amoladora Angular 4.5" 750W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567892',
            'marca': 'Bosch',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-LIJADORA-ORBITAL',
            'nombre': 'Lijadora Orbital 1/4 Hoja 200W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567893',
            'marca': 'Makita',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-ROUTER-MILWAUKEE',
            'nombre': 'Router de Mano 1/4" 1000W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567894',
            'marca': 'Milwaukee',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-CALADORA-SKIL',
            'nombre': 'Caladora Profesional 650W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567895',
            'marca': 'SKIL',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-MULTITOOL-DREMEL',
            'nombre': 'Multitool Rotativo con Accesorios',
            'unidad': 'pieza',
            'codigo_barras': '7503234567896',
            'marca': 'Dremel',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-PISTOLA-CALOR',
            'nombre': 'Pistola de Calor 2000W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567897',
            'marca': 'Wagner',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-ESMERIL-BANCO',
            'nombre': 'Esmeril de Banco 6" 350W',
            'unidad': 'pieza',
            'codigo_barras': '7503234567898',
            'marca': 'Truper',
        },
        {
            'categoria': cat_elec,
            'codigo': 'FERR-HERR-ELEC-SOLDADORA-LINCOLN',
            'nombre': 'Soldadora Eléctrica 140A',
            'unidad': 'pieza',
            'codigo_barras': '7503234567899',
            'marca': 'Lincoln Electric',
        },
    ])
    
    # HERRAMIENTAS MANUALES (10 productos)
    cat_manual = CategoriaMaestra.objects.get(codigo_categoria='MAN')
    productos.extend([
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-MARTILLO-CARPINTERO',
            'nombre': 'Martillo de Carpintero 16oz',
            'unidad': 'pieza',
            'codigo_barras': '7503234567900',
            'marca': 'Stanley',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-DESTORNILLADORES-SET',
            'nombre': 'Set Destornilladores Phillips y Planos (6 pzs)',
            'unidad': 'set',
            'contenido': Decimal('6.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567901',
            'marca': 'Truper',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-LLAVES-COMBINADAS',
            'nombre': 'Set Llaves Combinadas 8-19mm (12 pzs)',
            'unidad': 'set',
            'contenido': Decimal('12.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567902',
            'marca': 'Craftsman',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-ALICATES-SET',
            'nombre': 'Set Alicates (Universales, Corte, Punta)',
            'unidad': 'set',
            'contenido': Decimal('3.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567903',
            'marca': 'Klein Tools',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-SIERRA-MANUAL',
            'nombre': 'Sierra de Arco con Marco Metálico',
            'unidad': 'pieza',
            'codigo_barras': '7503234567904',
            'marca': 'Lenox',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-FLEXOMETRO-5M',
            'nombre': 'Flexómetro 5 metros x 25mm',
            'unidad': 'pieza',
            'contenido': Decimal('5.000'),
            'unidad_contenido': 'm',
            'codigo_barras': '7503234567905',
            'marca': 'Stanley',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-NIVEL-60CM',
            'nombre': 'Nivel de Burbuja 60cm Aluminio',
            'unidad': 'pieza',
            'contenido': Decimal('60.000'),
            'unidad_contenido': 'cm',
            'codigo_barras': '7503234567906',
            'marca': 'Stabila',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-ESCUADRA-30CM',
            'nombre': 'Escuadra Metálica 30cm',
            'unidad': 'pieza',
            'contenido': Decimal('30.000'),
            'unidad_contenido': 'cm',
            'codigo_barras': '7503234567907',
            'marca': 'Empire',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-CINCELES-SET',
            'nombre': 'Set Cinceles para Madera (6 pzs)',
            'unidad': 'set',
            'contenido': Decimal('6.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567908',
            'marca': 'Narex',
        },
        {
            'categoria': cat_manual,
            'codigo': 'FERR-HERR-MAN-PRENSA-C-6IN',
            'nombre': 'Prensa Tipo C 6 pulgadas',
            'unidad': 'pieza',
            'contenido': Decimal('6.000'),
            'unidad_contenido': 'in',
            'codigo_barras': '7503234567909',
            'marca': 'Irwin',
        },
    ])
    
    # INSTRUMENTOS DE MEDICIÓN (4 productos)
    cat_medicion = CategoriaMaestra.objects.get(codigo_categoria='MED')
    productos.extend([
        {
            'categoria': cat_medicion,
            'codigo': 'FERR-HERR-MED-MULTIMETRO-DIGITAL',
            'nombre': 'Multímetro Digital 600V',
            'unidad': 'pieza',
            'codigo_barras': '7503234567910',
            'marca': 'Fluke',
        },
        {
            'categoria': cat_medicion,
            'codigo': 'FERR-HERR-MED-CALIBRADOR-VERNIER',
            'nombre': 'Calibrador Vernier 150mm',
            'unidad': 'pieza',
            'contenido': Decimal('150.000'),
            'unidad_contenido': 'mm',
            'codigo_barras': '7503234567911',
            'marca': 'Mitutoyo',
        },
        {
            'categoria': cat_medicion,
            'codigo': 'FERR-HERR-MED-MICROMETRO-25MM',
            'nombre': 'Micrómetro Exterior 0-25mm',
            'unidad': 'pieza',
            'codigo_barras': '7503234567912',
            'marca': 'Starrett',
        },
        {
            'categoria': cat_medicion,
            'codigo': 'FERR-HERR-MED-TERMOMETRO-LASER',
            'nombre': 'Termómetro Infrarrojo con Láser',
            'unidad': 'pieza',
            'codigo_barras': '7503234567913',
            'marca': 'Raytek',
        },
    ])
    
    # TORNILLERÍA (2 productos)
    cat_torn = CategoriaMaestra.objects.get(codigo_categoria='TORN')
    productos.extend([
        {
            'categoria': cat_torn,
            'codigo': 'FERR-MAT-TORN-TORNILLOS-MADERA',
            'nombre': 'Tornillos para Madera 2" x 8 (100 pzs)',
            'unidad': 'caja',
            'contenido': Decimal('100.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567914',
            'marca': 'Grip-Rite',
        },
        {
            'categoria': cat_torn,
            'codigo': 'FERR-MAT-TORN-PIJAS-CONCRETO',
            'nombre': 'Pijas para Concreto 1/4" x 2" (50 pzs)',
            'unidad': 'caja',
            'contenido': Decimal('50.000'),
            'unidad_contenido': 'pzs',
            'codigo_barras': '7503234567915',
            'marca': 'Hilti',
        },
    ])
    
    # TUBERÍA (1 producto)
    cat_tuberia = CategoriaMaestra.objects.get(codigo_categoria='TUB')
    productos.extend([
        {
            'categoria': cat_tuberia,
            'codigo': 'FERR-MAT-TUB-PVC-HIDRAULICO-4IN',
            'nombre': 'Tubo PVC Hidráulico 4" x 6m',
            'unidad': 'pieza',
            'contenido': Decimal('6.000'),
            'unidad_contenido': 'm',
            'codigo_barras': '7503234567916',
            'marca': 'Pavco',
        },
    ])
    
    # MATERIAL ELÉCTRICO (1 producto)
    cat_elec_mat = CategoriaMaestra.objects.get(codigo_categoria='ELECMAT')
    productos.extend([
        {
            'categoria': cat_elec_mat,
            'codigo': 'FERR-MAT-ELECMAT-CABLE-12AWG',
            'nombre': 'Cable THW Calibre 12 AWG (100m)',
            'unidad': 'rollo',
            'contenido': Decimal('100.000'),
            'unidad_contenido': 'm',
            'codigo_barras': '7503234567917',
            'marca': 'Condumex',
        },
    ])
    
    # PINTURAS (2 productos)
    cat_pinturas = CategoriaMaestra.objects.get(codigo_categoria='PINT')
    productos.extend([
        {
            'categoria': cat_pinturas,
            'codigo': 'FERR-MAT-PINT-VINILICA-BLANCO-4L',
            'nombre': 'Pintura Vinílica Blanco Mate 4L',
            'unidad': 'cubeta',
            'contenido': Decimal('4.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7503234567918',
            'marca': 'Comex',
        },
        {
            'categoria': cat_pinturas,
            'codigo': 'FERR-MAT-PINT-ESMALTE-NEGRO-1L',
            'nombre': 'Esmalte Alquídico Negro Brillante 1L',
            'unidad': 'lata',
            'contenido': Decimal('1.000'),
            'unidad_contenido': 'l',
            'codigo_barras': '7503234567919',
            'marca': 'Sherwin-Williams',
        },
    ])
    
    return productos

def guardar_productos(productos_list):
    """Guardar la lista de productos en la base de datos"""
    productos_creados = 0
    productos_omitidos = 0
    
    for producto_data in productos_list:
        codigo = producto_data['codigo']
        
        # Verificar si ya existe
        if ProductoMaestro.objects.filter(codigo_global=codigo).exists():
            productos_omitidos += 1
            print(f"⚠️  Producto ya existe: {codigo}")
            continue
        
        # Crear el producto
        producto = ProductoMaestro.objects.create(
            categoria_maestra=producto_data['categoria'],
            codigo_global=codigo,
            nombre_comercial=producto_data['nombre'],
            unidad_medida=producto_data['unidad'],
            contenido=producto_data.get('contenido'),
            unidad_contenido=producto_data.get('unidad_contenido'),
            codigo_barras=producto_data.get('codigo_barras'),
            marca=producto_data.get('marca', ''),
            es_perecedero=producto_data.get('es_perecedero', False),
            requiere_pesaje=producto_data.get('requiere_pesaje', False),
            aplica_iva=producto_data.get('aplica_iva', True),
            iva_porcentaje=producto_data.get('iva_porcentaje', Decimal('16.00')),
            activo=True
        )
        
        productos_creados += 1
        print(f"✅ Creado: {codigo} - {producto.nombre_comercial}")
    
    return productos_creados, productos_omitidos

def main():
    """Función principal"""
    print("🏗️  Creando estructura base de catálogos...")
    crear_catalogos_base()
    print("✅ Estructura base creada")
    
    print("\n🛒 Creando 30 productos de ABARROTES (incluyendo a granel)...")
    productos_abarrotes = crear_productos_abarrotes()
    creados_abar, omitidos_abar = guardar_productos(productos_abarrotes)
    
    print(f"\n💊 Creando 30 productos de FARMACIA...")
    productos_farmacia = crear_productos_farmacia()
    creados_farm, omitidos_farm = guardar_productos(productos_farmacia)
    
    print(f"\n🔧 Creando 30 productos de FERRETERÍA...")
    productos_ferreteria = crear_productos_ferreteria()
    creados_ferr, omitidos_ferr = guardar_productos(productos_ferreteria)
    
    # Resumen
    total_creados = creados_abar + creados_farm + creados_ferr
    total_omitidos = omitidos_abar + omitidos_farm + omitidos_ferr
    
    print(f"\n📊 RESUMEN:")
    print(f"✅ Productos creados: {total_creados}")
    print(f"⚠️  Productos omitidos (ya existían): {total_omitidos}")
    print(f"📦 Total de productos en catálogo: {ProductoMaestro.objects.count()}")
    
    # Mostrar productos a granel creados
    productos_granel = ProductoMaestro.objects.filter(requiere_pesaje=True)
    print(f"\n⚖️  Productos A GRANEL creados: {productos_granel.count()}")
    for producto in productos_granel:
        print(f"   - {producto.codigo_global}: {producto.nombre_comercial}")

if __name__ == "__main__":
    main()