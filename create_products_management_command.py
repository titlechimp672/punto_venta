#!/usr/bin/env python3
"""
Management command to create 90 master catalog products
"""

import subprocess
import sys

# Script de creación de productos como string
CREATION_SCRIPT = '''
from apps.productos.models import CatalogoMaestro, DepartamentoMaestro, CategoriaMaestra, ProductoMaestro
from decimal import Decimal

# Crear catálogos base
catalogo_abar, _ = CatalogoMaestro.objects.get_or_create(
    codigo_catalogo='ABAR',
    defaults={'nombre': 'Abarrotes y Consumo', 'descripcion': 'Productos de consumo básico'}
)

catalogo_farm, _ = CatalogoMaestro.objects.get_or_create(
    codigo_catalogo='FARM',
    defaults={'nombre': 'Farmacia y Salud', 'descripcion': 'Medicamentos y productos de salud'}
)

catalogo_ferr, _ = CatalogoMaestro.objects.get_or_create(
    codigo_catalogo='FERR',
    defaults={'nombre': 'Ferretería y Construcción', 'descripcion': 'Herramientas y materiales'}
)

# Crear departamentos
depto_alimentos, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='ALIM', catalogo_maestro=catalogo_abar,
    defaults={'nombre': 'Alimentos'}
)

depto_bebidas, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='BEB', catalogo_maestro=catalogo_abar,
    defaults={'nombre': 'Bebidas'}
)

depto_limpieza, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='LIMP', catalogo_maestro=catalogo_abar,
    defaults={'nombre': 'Limpieza'}
)

depto_medicamentos, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='MED', catalogo_maestro=catalogo_farm,
    defaults={'nombre': 'Medicamentos'}
)

depto_cuidado, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='CUID', catalogo_maestro=catalogo_farm,
    defaults={'nombre': 'Cuidado Personal'}
)

depto_herramientas, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='HERR', catalogo_maestro=catalogo_ferr,
    defaults={'nombre': 'Herramientas'}
)

depto_materiales, _ = DepartamentoMaestro.objects.get_or_create(
    codigo_departamento='MAT', catalogo_maestro=catalogo_ferr,
    defaults={'nombre': 'Materiales'}
)

print("✅ Catálogos y departamentos creados")
'''

# Ejecutar el script
def run_django_script(script_content):
    """Ejecutar script de Django usando subprocess"""
    try:
        process = subprocess.run([
            'python3', 'manage.py', 'shell', '-c', script_content
        ], capture_output=True, text=True, cwd='/home/emellado/DjangoProyects/punto_venta')
        
        if process.returncode == 0:
            print("✅ Script ejecutado correctamente")
            print(process.stdout)
        else:
            print("❌ Error en la ejecución:")
            print(process.stderr)
            
        return process.returncode == 0
    except Exception as e:
        print(f"❌ Error ejecutando script: {e}")
        return False

if __name__ == "__main__":
    print("🏗️  Creando estructura base...")
    run_django_script(CREATION_SCRIPT)