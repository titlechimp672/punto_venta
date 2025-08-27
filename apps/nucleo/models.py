import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

# ============================================================================
# MODELOS SAAS MULTI-TENANT (5 modelos)
# ============================================================================

class Cliente(models.Model):
    """Cliente SaaS (empresario que contrata el servicio)"""
    PLANES_CHOICES = [
        ('gratuito', 'Gratuito'),
        ('basico', 'Básico'),
        ('profesional', 'Profesional'),
        ('empresarial', 'Empresarial'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    nombre = models.CharField(max_length=200)
    rfc = models.CharField(max_length=13, unique=True, null=True, blank=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    suscripcion_activa = models.BooleanField(default=True)
    plan_actual = models.CharField(max_length=50, choices=PLANES_CHOICES, default='gratuito')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    direccion_fiscal = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"{self.nombre} ({self.email})"


class TipoNegocio(models.Model):
    """Tipos de negocio predefinidos con configuración específica"""
    TIPOS_NEGOCIO_CHOICES = [
        ('abarrotes', 'Abarrotes'),
        ('farmacia', 'Farmacia'),
        ('ferreteria', 'Ferretería'),
        ('papeleria', 'Papelería'),
        ('carniceria', 'Carnicería'),
        ('panaderia', 'Panadería'),
        ('general', 'Tienda General'),
    ]
    
    codigo = models.CharField(max_length=20, unique=True, primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    configuracion_default = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = "Tipo de Negocio"
        verbose_name_plural = "Tipos de Negocio"
    
    def __str__(self):
        return self.nombre


class Negocio(models.Model):
    """Tienda/establecimiento del cliente"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='negocios')
    nombre = models.CharField(max_length=200)
    tipo_negocio = models.ForeignKey(TipoNegocio, on_delete=models.PROTECT)
    
    # Datos fiscales y comerciales
    rfc_negocio = models.CharField(max_length=13, blank=True, null=True)
    razon_social = models.CharField(max_length=200, blank=True, null=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    
    # Ubicación
    direccion = models.TextField()
    ciudad = models.CharField(max_length=100)
    estado = models.CharField(max_length=100)
    codigo_postal = models.CharField(max_length=10)
    
    # Horarios de operación
    horario_apertura = models.TimeField(null=True, blank=True)
    horario_cierre = models.TimeField(null=True, blank=True)
    
    # Control y configuración
    configuracion = models.JSONField(default=dict, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Negocio"
        verbose_name_plural = "Negocios"
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"{self.nombre} - {self.cliente.nombre}"


class PlanSuscripcion(models.Model):
    """Planes de suscripción SaaS disponibles"""
    codigo = models.CharField(max_length=20, unique=True, primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio_mensual = models.DecimalField(max_digits=10, decimal_places=2)
    precio_anual = models.DecimalField(max_digits=10, decimal_places=2)
    max_usuarios = models.IntegerField()
    max_negocios = models.IntegerField()
    caracteristicas = models.JSONField(default=list)
    
    class Meta:
        verbose_name = "Plan de Suscripción"
        verbose_name_plural = "Planes de Suscripción"
    
    def __str__(self):
        return self.nombre


class ConfiguracionEmpresa(models.Model):
    """Configuración específica de empresa para cada negocio"""
    FRECUENCIAS_BACKUP = [
        ('diario', 'Diario'),
        ('semanal', 'Semanal'),
        ('mensual', 'Mensual'),
    ]
    
    negocio = models.OneToOneField(Negocio, on_delete=models.CASCADE, related_name='configuracion_empresa')
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    logo_ticket = models.ImageField(upload_to='logos/tickets/', blank=True, null=True)
    colores_tema = models.JSONField(default=dict, blank=True)
    impresora_habilitada = models.BooleanField(default=False)
    bascula_habilitada = models.BooleanField(default=False)
    lector_codigo_habilitado = models.BooleanField(default=False)
    config_impresora = models.JSONField(default=dict, blank=True)
    backup_automatico = models.BooleanField(default=True)
    frecuencia_backup = models.CharField(max_length=20, choices=FRECUENCIAS_BACKUP, default='diario')
    
    class Meta:
        verbose_name = "Configuración de Empresa"
        verbose_name_plural = "Configuraciones de Empresa"
    
    def __str__(self):
        return f"Config. {self.negocio.nombre}"


# ============================================================================
# MODELOS DE AUTENTICACIÓN OPERATIVA (4 modelos)
# ============================================================================

class RolOperativo(models.Model):
    """Roles específicos para usuarios operativos del negocio"""
    ROLES_PREDEFINIDOS = [
        ('administrador', 'Administrador'),
        ('cajero', 'Cajero'),
        ('encargado_inventario', 'Encargado de Inventario'),
        ('encargado_general', 'Encargado General'),
    ]
    
    codigo = models.CharField(max_length=50, choices=ROLES_PREDEFINIDOS, unique=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    
    # Permisos granulares por app (JSONField con listas de permisos)
    permisos_ventas = models.JSONField(default=list, blank=True)
    permisos_productos = models.JSONField(default=list, blank=True)
    permisos_inventario = models.JSONField(default=list, blank=True)
    permisos_proveedores = models.JSONField(default=list, blank=True)
    permisos_clientes = models.JSONField(default=list, blank=True)
    permisos_panel_control = models.JSONField(default=list, blank=True)
    permisos_nucleo = models.JSONField(default=list, blank=True)
    
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Rol Operativo"
        verbose_name_plural = "Roles Operativos"
    
    def __str__(self):
        return self.nombre


class UsuarioOperativo(models.Model):
    """Usuarios operativos del negocio que usan el sistema POS"""
    # Extiende Django User para contexto multi-tenant
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='usuario_operativo')
    negocio = models.ForeignKey(Negocio, on_delete=models.CASCADE, related_name='usuarios_operativos')
    rol = models.ForeignKey(RolOperativo, on_delete=models.PROTECT)
    codigo_empleado = models.CharField(max_length=20, blank=True, null=True)
    activo = models.BooleanField(default=True)
    requiere_cambio_password = models.BooleanField(default=True)
    ultimo_login = models.DateTimeField(blank=True, null=True)
    intentos_login_fallidos = models.IntegerField(default=0)
    bloqueado_hasta = models.DateTimeField(blank=True, null=True)
    configuracion_personal = models.JSONField(default=dict, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios_creados')
    
    class Meta:
        verbose_name = "Usuario Operativo"
        verbose_name_plural = "Usuarios Operativos"
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.negocio.nombre}"


class SesionOperativa(models.Model):
    """Registro de sesiones de usuarios operativos para auditoría"""
    usuario = models.ForeignKey(UsuarioOperativo, on_delete=models.CASCADE, related_name='sesiones')
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    inicio_sesion = models.DateTimeField(auto_now_add=True)
    ultimo_acceso = models.DateTimeField(auto_now=True)
    fin_sesion = models.DateTimeField(blank=True, null=True)
    activa = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Sesión Operativa"
        verbose_name_plural = "Sesiones Operativas"
        ordering = ['-inicio_sesion']
    
    def __str__(self):
        return f"Sesión {self.usuario.user.username} - {self.inicio_sesion}"


class LogActividad(models.Model):
    """Log de actividades de usuarios operativos para auditoría"""
    TIPOS_ACTIVIDAD = [
        ('login', 'Login'), ('logout', 'Logout'), ('venta', 'Venta realizada'),
        ('producto_creado', 'Producto creado'), ('producto_editado', 'Producto editado'),
        ('inventario_ajuste', 'Ajuste de inventario'), ('corte_caja', 'Corte de caja'),
        ('configuracion', 'Cambio de configuración'), ('usuario_creado', 'Usuario creado'),
        ('usuario_editado', 'Usuario editado'),
    ]
    
    usuario = models.ForeignKey(UsuarioOperativo, on_delete=models.CASCADE, related_name='actividades')
    tipo = models.CharField(max_length=50, choices=TIPOS_ACTIVIDAD)
    descripcion = models.TextField()
    app_origen = models.CharField(max_length=50, blank=True)  # 'ventas', 'productos', etc.
    objeto_id = models.CharField(max_length=100, blank=True)  # ID del objeto afectado
    objeto_tipo = models.CharField(max_length=50, blank=True)  # Tipo del objeto
    detalles = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Log de Actividad"
        verbose_name_plural = "Logs de Actividad"
        ordering = ['-fecha_hora']
    
    def __str__(self):
        return f"{self.usuario.user.username} - {self.tipo} - {self.fecha_hora}"
