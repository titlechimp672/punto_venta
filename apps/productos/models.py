from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class CatalogoMaestro(models.Model):
    """
    Catálogo principal por tipo de negocio (Abarrotes, Ferretería, Farmacia)
    GLOBAL - Administrado por la empresa SaaS
    """
    TIPOS_NEGOCIO = [
        ('abarrotes', 'Abarrotes'),
        ('ferreteria', 'Ferretería'),
        ('farmacia', 'Farmacia'),
        ('papeleria', 'Papelería'),
        ('carniceria', 'Carnicería'),
        ('panaderia', 'Panadería'),
        ('general', 'General'),
    ]
    
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(null=True, blank=True)
    tipo_negocio = models.CharField(max_length=20, choices=TIPOS_NEGOCIO)
    codigo_catalogo = models.CharField(max_length=10, unique=True, 
                                     help_text="Código único del catálogo (ej: ABAR, FERR, FARM)")
    
    # Control
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Catálogo Maestro"
        verbose_name_plural = "Catálogos Maestros"
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.codigo_catalogo})"


class DepartamentoMaestro(models.Model):
    """
    Departamento dentro del catálogo maestro (Bebidas, Lácteos, Limpieza)
    GLOBAL - Reutilizable entre negocios del mismo tipo
    """
    catalogo_maestro = models.ForeignKey(CatalogoMaestro, on_delete=models.CASCADE, 
                                       related_name='departamentos')
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(null=True, blank=True)
    codigo_departamento = models.CharField(max_length=10, 
                                         help_text="Código único dentro del catálogo (ej: BEB, LAC, LIM)")
    orden = models.PositiveIntegerField(default=0, help_text="Para ordenar en UI")
    
    # Control
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Departamento Maestro"
        verbose_name_plural = "Departamentos Maestros"
        ordering = ['orden', 'nombre']
        unique_together = ['catalogo_maestro', 'codigo_departamento']
    
    def __str__(self):
        return f"{self.catalogo_maestro.codigo_catalogo}-{self.codigo_departamento}: {self.nombre}"


class CategoriaMaestra(models.Model):
    """
    Categoría específica dentro del departamento (Refrescos, Jugos, Agua)
    GLOBAL - Consistente entre todos los negocios
    """
    departamento_maestro = models.ForeignKey(DepartamentoMaestro, on_delete=models.CASCADE, 
                                           related_name='categorias')
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(null=True, blank=True)
    codigo_categoria = models.CharField(max_length=10,
                                      help_text="Código único dentro del departamento (ej: REF, JUG, AGU)")
    orden = models.PositiveIntegerField(default=0, help_text="Para ordenar en UI")
    
    # Control
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Categoría Maestra"
        verbose_name_plural = "Categorías Maestras"
        ordering = ['orden', 'nombre']
        unique_together = ['departamento_maestro', 'codigo_categoria']
    
    def __str__(self):
        return f"{self.departamento_maestro.catalogo_maestro.codigo_catalogo}-{self.departamento_maestro.codigo_departamento}-{self.codigo_categoria}: {self.nombre}"
    
    @property
    def codigo_completo(self):
        """Retorna código jerárquico completo: ABAR-BEB-REF"""
        return f"{self.departamento_maestro.catalogo_maestro.codigo_catalogo}-{self.departamento_maestro.codigo_departamento}-{self.codigo_categoria}"


class ProductoMaestro(models.Model):
    """
    Producto específico del catálogo maestro
    GLOBAL - Solo información descriptiva, SIN PRECIOS
    Los precios se configuran por negocio en ventas.ProductoNegocio
    """
    UNIDADES_MEDIDA = [
        ('pieza', 'Pieza'),
        ('kg', 'Kilogramo'),
        ('g', 'Gramo'),
        ('l', 'Litro'),
        ('ml', 'Mililitro'),
        ('m', 'Metro'),
        ('cm', 'Centímetro'),
        ('caja', 'Caja'),
        ('paquete', 'Paquete'),
        ('bolsa', 'Bolsa'),
        ('frasco', 'Frasco'),
        ('lata', 'Lata'),
        ('botella', 'Botella'),
    ]
    
    # Relación jerárquica
    categoria_maestra = models.ForeignKey(CategoriaMaestra, on_delete=models.CASCADE, 
                                        related_name='productos')
    
    # Códigos identificadores GLOBALES
    codigo_global = models.CharField(max_length=50, unique=True,
                                   help_text="Código único global del producto (ej: ABAR-BEB-REF-COCA-600)")
    codigo_barras = models.CharField(max_length=50, null=True, blank=True,
                                   help_text="Código de barras estándar (EAN, UPC, etc.)")
    
    # Información descriptiva del producto (SIN PRECIOS)
    nombre_comercial = models.CharField(max_length=200, 
                                      help_text="Nombre comercial completo (ej: Coca-Cola 600ml)")
    descripcion = models.TextField(null=True, blank=True)
    marca = models.CharField(max_length=100, null=True, blank=True)
    
    # Características físicas
    unidad_medida = models.CharField(max_length=20, choices=UNIDADES_MEDIDA, default='pieza')
    contenido = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True,
                                  help_text="Contenido del producto (ej: 600 para 600ml)")
    unidad_contenido = models.CharField(max_length=10, null=True, blank=True,
                                      help_text="Unidad del contenido (ml, g, etc.)")
    
    # Características especiales
    es_perecedero = models.BooleanField(default=False, 
                                      help_text="Si el producto tiene fecha de caducidad")
    requiere_pesaje = models.BooleanField(default=False, 
                                        help_text="Si el producto se vende por peso")
    
    # Control de impuestos (configuración base)
    aplica_iva = models.BooleanField(default=True)
    iva_porcentaje = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('16.00'),
                                       validators=[MinValueValidator(Decimal('0.00')), 
                                                 MaxValueValidator(Decimal('100.00'))])
    
    # Control y auditoría
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Producto Maestro"
        verbose_name_plural = "Productos Maestros"
        ordering = ['categoria_maestra', 'nombre_comercial']
        indexes = [
            models.Index(fields=['codigo_global']),
            models.Index(fields=['codigo_barras']),
            models.Index(fields=['nombre_comercial']),
            models.Index(fields=['categoria_maestra', 'activo']),
        ]
    
    def __str__(self):
        return f"{self.codigo_global}: {self.nombre_comercial}"
    
    @property
    def nombre_completo_categoria(self):
        """Retorna el nombre completo con la jerarquía de categorías"""
        return f"{self.categoria_maestra.codigo_completo} > {self.nombre_comercial}"
    
    @property
    def contenido_formateado(self):
        """Retorna el contenido formateado (ej: 600ml, 1.5L)"""
        if self.contenido and self.unidad_contenido:
            return f"{self.contenido}{self.unidad_contenido}"
        return None


class ConfiguracionCatalogo(models.Model):
    """
    Permite al negocio personalizar qué catálogos maestros usar
    Un abarrotero puede activar solo "Abarrotes"
    Una farmacia puede activar "Farmacia" + "Abarrotes" (productos básicos)
    """
    negocio = models.ForeignKey('nucleo.Negocio', on_delete=models.CASCADE, 
                              related_name='configuraciones_catalogo')
    catalogos_activos = models.ManyToManyField(CatalogoMaestro, 
                                             related_name='negocios_activos')
    
    # Control
    fecha_configuracion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Configuración de Catálogo"
        verbose_name_plural = "Configuraciones de Catálogos"
        unique_together = ['negocio']
    
    def __str__(self):
        catalogos = ", ".join([cat.nombre for cat in self.catalogos_activos.all()])
        return f"{self.negocio.nombre}: {catalogos}"