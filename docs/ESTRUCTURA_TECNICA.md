# 🏪 ESTRUCTURA DEL PROYECTO - SISTEMA PUNTO DE VENTA

## 💻 **ESTRUCTURA TÉCNICA ACTUALIZADA**

### 🎯 **MISIÓN Y RESPONSABILIDADES POR APP**

Definición clara del propósito, separación conceptual y límites de cada aplicación para evitar duplicación de funcionalidades.

#### **🏗️ `nucleo/` - INFRAESTRUCTURA SAAS + AUTENTICACIÓN**
**🎯 Misión:** Gestionar la arquitectura multi-tenant y autenticación del sistema
**📋 Responsabilidades implementadas:**
- ✅ Gestión de Clientes (empresarios que contratan el servicio)
- ✅ Gestión de Negocios (tiendas/establecimientos de cada cliente)
- ✅ Tipos de Negocio predefinidos (abarrotes, ferretería, farmacia)
- ✅ Autenticación con Django Auth (login/logout)
- ✅ Portal cliente multi-negocio con dashboard
- ✅ Wizard de configuración de negocio
- ✅ Middleware multi-tenant detectando contexto por URL
- ✅ Templates base reutilizables
- ❌ **NO:** Funcionalidades específicas del negocio

#### **📦 `productos/` - CATÁLOGO MAESTRO GLOBAL**
**🎯 Misión:** Gestión del catálogo maestro compartido entre todos los negocios
**📋 Responsabilidades implementadas:**
- ✅ Estructura jerárquica: CatalogoMaestro → DepartamentoMaestro → CategoriaMaestra → ProductoMaestro
- ✅ 90+ productos maestros creados (abarrotes, farmacia, ferretería)
- ✅ Sistema de códigos globales únicos auto-generados
- ✅ Manejo de códigos de barras EAN-13
- ✅ Productos especiales: perecederos y a granel (requiere_pesaje)
- ✅ Unidades de medida estándar con contenido formateado
- ✅ IVA configurable por producto (16% por defecto)
- ✅ Sistema de búsqueda y filtrado
- ❌ **NO:** Precios o inventario (eso es por negocio)

#### **🏪 `ventas/` - CONFIGURACIÓN COMERCIAL Y POS**
**🎯 Misión:** Configuración de productos por negocio y operaciones de venta
**📋 Responsabilidades implementadas:**
- ✅ Modelo ProductoNegocio: vincula productos maestros con precios locales
- ✅ Gestión de precios: compra, venta, mayoreo
- ✅ Márgenes de ganancia calculados automáticamente
- ✅ Sistema de códigos locales (SKU interno)
- ✅ Vista de productos configurados del negocio con filtros
- ✅ Catálogo maestro explorable con búsqueda en tiempo real (200ms delay)
- ✅ Configuración de productos desde catálogo con modal AJAX
- ✅ Creación de productos personalizados cuando no existen en catálogo
- ✅ Detección de duplicados para evitar conflictos en POS
- ✅ IVA simplificado (checkbox sin cálculos dinámicos)
- ✅ Modelos de Venta y DetalleVenta preparados
- ⏳ Interface POS principal (pendiente)
- ⏳ Procesamiento de pagos (pendiente)

#### **📊 `inventario/` - CONTROL DE STOCK**
**🎯 Misión:** Gestión y control de existencias
**📋 Responsabilidades implementadas:**
- ✅ Modelo StockProducto: control de stock por producto
- ✅ Sistema de stock mínimo y alertas
- ✅ MovimientoInventario: historial de entradas/salidas
- ✅ Tipos de movimiento: entrada, salida, ajuste, inicial, venta, devolucion
- ✅ Creación automática de stock inicial al configurar producto
- ✅ Integración con ProductoNegocio (OneToOne)
- ✅ Auditoría completa de movimientos con usuario y timestamps
- ⏳ Vistas de gestión de inventario (pendiente)
- ⏳ Reportes de stock (pendiente)

---

### 🗄️ **MODELOS DE BASE DE DATOS IMPLEMENTADOS**

#### **NUCLEO - Modelos Core (3 modelos)**
```python
class Cliente(models.Model):
    id = models.UUIDField(primary_key=True)
    email = models.EmailField(unique=True)
    nombre = models.CharField(max_length=200)
    telefono = models.CharField(max_length=15)
    suscripcion_activa = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

class TipoNegocio(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()

class Negocio(models.Model):
    id = models.UUIDField(primary_key=True)
    cliente = models.ForeignKey(Cliente)
    nombre = models.CharField(max_length=200)
    tipo_negocio = models.ForeignKey(TipoNegocio)
    direccion = models.TextField()
    telefono = models.CharField(max_length=15)
    activo = models.BooleanField(default=True)
```

#### **PRODUCTOS - Catálogo Maestro Global (4 modelos)**
```python
class CatalogoMaestro(models.Model):
    """Catálogos por tipo de negocio"""
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)  # "Abarrotes", "Farmacia", "Ferretería"
    activo = models.BooleanField(default=True)

class DepartamentoMaestro(models.Model):
    """Departamentos del catálogo"""
    catalogo_maestro = models.ForeignKey(CatalogoMaestro)
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)  # "Bebidas", "Lácteos", "Medicamentos"

class CategoriaMaestra(models.Model):
    """Categorías dentro del departamento"""
    departamento_maestro = models.ForeignKey(DepartamentoMaestro)
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=100)  # "Refrescos", "Jugos", "Analgésicos"

class ProductoMaestro(models.Model):
    """Productos del catálogo maestro global"""
    categoria_maestra = models.ForeignKey(CategoriaMaestra)
    codigo_global = models.CharField(max_length=20, unique=True)  # Auto-generado
    codigo_barras = models.CharField(max_length=50, blank=True)
    nombre_comercial = models.CharField(max_length=200)
    marca = models.CharField(max_length=100, blank=True)
    unidad_medida = models.CharField(max_length=20, choices=UNIDADES)
    contenido = models.DecimalField(max_digits=10, decimal_places=3, null=True)
    requiere_pesaje = models.BooleanField(default=False)  # Para productos a granel
    es_perecedero = models.BooleanField(default=False)
    aplica_iva = models.BooleanField(default=True)
    iva_porcentaje = models.DecimalField(default=16.00)
    activo = models.BooleanField(default=True)
```

#### **VENTAS - Configuración Comercial (3 modelos)**
```python
class ProductoNegocio(models.Model):
    """Configuración LOCAL del producto por negocio"""
    negocio = models.ForeignKey(Negocio)
    producto_maestro = models.ForeignKey(ProductoMaestro)
    
    # Códigos locales opcionales
    sku_local = models.CharField(max_length=50, blank=True)
    codigo_interno = models.CharField(max_length=50, blank=True)
    
    # PRECIOS - Responsabilidad del CLIENTE
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2)
    precio_venta = models.DecimalField(max_digits=10, decimal_places=2)
    margen_ganancia = models.DecimalField(max_digits=8, decimal_places=2)  # Calculado
    precio_mayoreo = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    cantidad_mayoreo = models.PositiveIntegerField(default=12)
    
    # Configuración local
    activo_en_negocio = models.BooleanField(default=True)
    visible_en_pos = models.BooleanField(default=True)
    aplica_iva_local = models.BooleanField(null=True)  # Override del maestro
    
    # Auditoría
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    agregado_por = models.ForeignKey(User)
    
    class Meta:
        unique_together = ['negocio', 'producto_maestro']

class Venta(models.Model):
    """Registro de venta realizada"""
    negocio = models.ForeignKey(Negocio)
    cajero = models.ForeignKey(User)
    cliente = models.ForeignKey(Cliente, null=True)
    folio = models.CharField(max_length=20, unique=True)
    fecha = models.DateTimeField(auto_now_add=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    iva_total = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    estado = models.CharField(max_length=15, default='completada')

class DetalleVenta(models.Model):
    """Detalle de productos vendidos"""
    venta = models.ForeignKey(Venta)
    producto_negocio = models.ForeignKey(ProductoNegocio)
    cantidad = models.DecimalField(max_digits=8, decimal_places=2)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    iva_linea = models.DecimalField(max_digits=10, decimal_places=2)
    total_linea = models.DecimalField(max_digits=10, decimal_places=2)
```

#### **INVENTARIO - Control de Stock (2 modelos)**
```python
class StockProducto(models.Model):
    """Stock actual por producto del negocio"""
    producto_negocio = models.OneToOneField(ProductoNegocio)
    cantidad_actual = models.DecimalField(max_digits=10, decimal_places=3)
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=3)
    fecha_ultima_entrada = models.DateTimeField(null=True)
    fecha_ultimo_inventario = models.DateTimeField(null=True)

class MovimientoInventario(models.Model):
    """Historial de movimientos de inventario"""
    stock_producto = models.ForeignKey(StockProducto)
    tipo = models.CharField(max_length=20, choices=TIPOS_MOVIMIENTO)
    motivo = models.CharField(max_length=20, choices=MOTIVOS)
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)
    cantidad_anterior = models.DecimalField(max_digits=10, decimal_places=3)
    cantidad_nueva = models.DecimalField(max_digits=10, decimal_places=3)
    referencia = models.CharField(max_length=50, blank=True)  # Folio venta, etc
    usuario = models.ForeignKey(User)
    fecha = models.DateTimeField(auto_now_add=True)
    notas = models.TextField(blank=True)
```

---

### 🌐 **VISTAS Y TEMPLATES IMPLEMENTADOS**

#### **NUCLEO - Portal Cliente**
- ✅ `ClienteLoginView`: Login con email/contraseña
- ✅ `ClienteLogoutView`: Logout seguro
- ✅ `ClienteRegistroView`: Registro de nuevos clientes
- ✅ `DashboardClienteView`: Portal multi-negocio
- ✅ `CrearNegocioView`: Wizard de configuración
- ✅ Templates: login.html, registro.html, dashboard_cliente.html

#### **VENTAS - Gestión de Productos**
- ✅ `ProductosNegocioListView`: Lista productos configurados con filtros
- ✅ `CatalogoMaestroView`: Explorar catálogo maestro con búsqueda
- ✅ `EditarProductoNegocioView`: Editar configuración local
- ✅ `AgregarProductoAjaxView`: AJAX para agregar del catálogo
- ✅ `CrearProductoPersonalizadoAjaxView`: AJAX para productos custom
- ✅ `BuscarProductosAjaxView`: Búsqueda en tiempo real (200ms)
- ✅ Templates: productos_negocio_list.html, catalogo_maestro.html

---

### 📁 **ESTRUCTURA DE ARCHIVOS ACTUAL**

```
punto_venta/
├── apps/
│   ├── nucleo/
│   │   ├── models.py         ✅ Cliente, TipoNegocio, Negocio
│   │   ├── views.py          ✅ Portal cliente, dashboard
│   │   ├── forms.py          ✅ Formularios de registro/login
│   │   ├── urls.py           ✅ Rutas configuradas
│   │   └── admin.py          ✅ Admin configurado
│   │
│   ├── productos/
│   │   ├── models.py         ✅ Catálogo maestro completo
│   │   ├── admin.py          ✅ Admin jerárquico
│   │   └── management/
│   │       └── commands/
│   │           └── crear_productos_maestros.py  ✅ 90+ productos
│   │
│   ├── ventas/
│   │   ├── models.py         ✅ ProductoNegocio, Venta, DetalleVenta
│   │   ├── views.py          ✅ 6 vistas implementadas
│   │   ├── forms.py          ✅ Formularios de productos
│   │   ├── urls.py           ✅ Rutas AJAX y vistas
│   │   └── admin.py          ✅ Admin configurado
│   │
│   └── inventario/
│       ├── models.py         ✅ StockProducto, MovimientoInventario
│       └── admin.py          ✅ Admin básico
│
├── templates/
│   ├── base/
│   │   ├── base.html         ✅ Layout principal Bootstrap 5
│   │   └── components/
│   │       └── sidebar_cliente.html  ✅ Navegación lateral
│   │
│   ├── nucleo/
│   │   ├── login.html        ✅ Login responsivo
│   │   ├── registro.html     ✅ Registro con validación
│   │   └── dashboard_cliente.html  ✅ Portal multi-negocio
│   │
│   └── ventas/
│       ├── productos_negocio_list.html  ✅ Lista con filtros
│       ├── catalogo_maestro.html        ✅ Búsqueda en tiempo real
│       └── editar_producto_negocio.html ✅ Formulario edición
│
├── static/
│   ├── css/
│   │   └── styles.css        ✅ Estilos personalizados
│   └── js/
│       └── main.js           ✅ JavaScript base
│
├── punto_venta/
│   ├── settings.py           ✅ Configuración Django
│   └── urls.py               ✅ URLs principales
│
├── db.sqlite3                ✅ Base de datos con datos
├── requirements.txt          ✅ Dependencias Python
└── crear_productos_maestros.py  ✅ Script de población
```

---

### 🚀 **FUNCIONALIDADES IMPLEMENTADAS**

#### **Sistema Multi-tenant**
- ✅ Un cliente puede tener múltiples negocios
- ✅ Cada negocio tiene su propia configuración
- ✅ URLs estructuradas: /negocio/{uuid}/...
- ✅ Contexto automático por middleware

#### **Catálogo Maestro Global**
- ✅ 90+ productos pre-cargados
- ✅ 3 catálogos: Abarrotes, Farmacia, Ferretería
- ✅ Jerarquía completa de 3 niveles
- ✅ Productos a granel con requiere_pesaje
- ✅ Códigos únicos auto-generados

#### **Configuración de Productos por Negocio**
- ✅ Agregar productos del catálogo con precios locales
- ✅ Crear productos personalizados no existentes
- ✅ Detección de duplicados automática
- ✅ Búsqueda en tiempo real (200ms delay)
- ✅ Filtros por categoría y estado
- ✅ Cálculo automático de márgenes

#### **Control de Inventario**
- ✅ Stock inicial al configurar producto
- ✅ Registro de movimientos con auditoría
- ✅ Sistema de alertas por stock mínimo
- ✅ Integración con ventas (preparado)

---

### 📊 **ESTADÍSTICAS DEL PROYECTO**

- **Apps implementadas:** 4 de 7 planeadas
- **Modelos creados:** 12 modelos funcionales
- **Vistas desarrolladas:** 11 vistas completas
- **Templates creados:** 8 templates responsivos
- **Productos en catálogo:** 90+ productos reales
- **Líneas de código:** ~3,500 líneas Python
- **Cobertura funcional:** 60% del sistema core

---

### 🎯 **PRÓXIMOS PASOS RECOMENDADOS**

1. **Interface POS Principal** (ventas/)
   - Vista de punto de venta
   - Carrito de compras
   - Procesamiento de pagos
   - Generación de tickets

2. **Gestión de Inventario** (inventario/)
   - Vistas de control de stock
   - Ajustes manuales
   - Reportes de inventario
   - Alertas automáticas

3. **Sistema de Clientes** (clientes/)
   - CRUD de clientes
   - Sistema de créditos
   - Historial de compras

4. **Panel de Control** (panel_control/)
   - Dashboard con KPIs
   - Reportes de ventas
   - Análisis financiero

---

### 💡 **DECISIONES TÉCNICAS IMPORTANTES**

1. **IVA Simplificado**: Se optó por checkbox simple sin cálculos dinámicos para simplicidad
2. **Búsqueda con 200ms delay**: Balance entre responsividad y performance
3. **Productos personalizados**: Permite flexibilidad cuando el catálogo no tiene el producto
4. **Stock con decimales**: Soporta productos a granel y por peso
5. **Códigos duales**: Código global del catálogo + SKU local opcional

---

### 🔒 **SEGURIDAD Y BUENAS PRÁCTICAS**

- ✅ CSRF protection en todos los formularios
- ✅ Login required en vistas protegidas
- ✅ Validación de permisos por negocio
- ✅ Sanitización de inputs
- ✅ Transacciones atómicas en operaciones críticas
- ✅ Auditoría con usuario y timestamps

---

**Última actualización:** Enero 2025
**Estado:** Sistema funcional con módulos core implementados
**Ambiente:** Desarrollo local con SQLite