# Sistema de Punto de Venta - Django

Sistema de punto de venta desarrollado con Django para gestión de inventario y ventas.

## Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)
- Git

## Instalación en Windows

### 1. Clonar el repositorio

```bash
git clone https://github.com/titlechimp672/punto_venta.git
cd punto_venta
```

### 2. Crear entorno virtual

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows Command Prompt:
venv\Scripts\activate

# En Windows PowerShell:
venv\Scripts\Activate.ps1

# Si da error en PowerShell, ejecutar primero:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

```bash
python manage.py migrate
```

### 5. Crear superusuario (opcional)

```bash
python manage.py createsuperuser
```

### 6. Cargar datos iniciales (opcional)

```bash
python manage.py poblar_datos_iniciales
python manage.py poblar_catalogo_maestro
```

### 7. Ejecutar el servidor

```bash
python manage.py runserver
```

El sistema estará disponible en: http://127.0.0.1:8000/

## Instalación en Linux/Mac

### 1. Clonar el repositorio

```bash
git clone https://github.com/titlechimp672/punto_venta.git
cd punto_venta
```

### 2. Crear entorno virtual

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

```bash
python manage.py migrate
```

### 5. Crear superusuario (opcional)

```bash
python manage.py createsuperuser
```

### 6. Cargar datos iniciales (opcional)

```bash
python manage.py poblar_datos_iniciales
python manage.py poblar_catalogo_maestro
```

### 7. Ejecutar el servidor

```bash
python manage.py runserver
```

## Estructura del Proyecto

- `apps/` - Aplicaciones Django del proyecto
  - `nucleo/` - App principal con autenticación y modelos base
  - `ventas/` - Gestión de ventas y punto de venta
  - `productos/` - Gestión de catálogo maestro de productos
  - `inventario/` - Control de inventario y alertas
- `static/` - Archivos estáticos (CSS, JS, imágenes)
- `templates/` - Plantillas HTML
- `docs/` - Documentación del proyecto

## Características

- Sistema de punto de venta (POS)
- Gestión de inventario
- Catálogo maestro de productos
- Alertas de stock bajo
- Reportes de ventas
- Multi-negocio por cliente
- Dashboard de análisis

## Notas Importantes

- La base de datos SQLite está excluida del repositorio
- El entorno virtual no está incluido y debe crearse localmente
- Los archivos estáticos compilados están excluidos