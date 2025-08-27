"""
Configuración de logging mejorado para operaciones críticas
Sistema de auditoría y monitoreo de actividades importantes
"""

import logging
import json
from datetime import datetime
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()

# Configurar logger específico para operaciones críticas
critical_logger = logging.getLogger('critical_operations')

class CriticalOperationLogger:
    """
    Logger especializado para operaciones críticas del sistema POS
    """
    
    @staticmethod
    def log_venta(venta, user, detalles_extra=None):
        """Registra una venta completada"""
        try:
            log_data = {
                'operation': 'VENTA_COMPLETADA',
                'timestamp': datetime.now().isoformat(),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username
                },
                'venta': {
                    'folio': venta.folio,
                    'total': str(venta.total),
                    'metodo_pago': venta.metodo_pago,
                    'negocio_id': str(venta.negocio.id),
                    'productos_count': venta.detalles.count()
                },
                'extras': detalles_extra or {}
            }
            
            critical_logger.info(
                f"VENTA_COMPLETADA - Folio: {venta.folio} - Total: ${venta.total} - Usuario: {user.email}",
                extra={'structured_data': log_data}
            )
            
        except Exception as e:
            critical_logger.error(f"Error logging venta: {str(e)}")
    
    @staticmethod
    def log_ajuste_stock(producto_negocio, user, cantidad_anterior, cantidad_nueva, tipo_movimiento, motivo=""):
        """Registra ajustes de inventario"""
        try:
            log_data = {
                'operation': 'AJUSTE_INVENTARIO',
                'timestamp': datetime.now().isoformat(),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username
                },
                'producto': {
                    'id': producto_negocio.id,
                    'nombre': producto_negocio.producto_maestro.nombre_comercial,
                    'negocio_id': str(producto_negocio.negocio.id)
                },
                'cambio_stock': {
                    'anterior': str(cantidad_anterior),
                    'nueva': str(cantidad_nueva),
                    'diferencia': str(cantidad_nueva - cantidad_anterior),
                    'tipo_movimiento': tipo_movimiento,
                    'motivo': motivo
                }
            }
            
            critical_logger.warning(
                f"AJUSTE_INVENTARIO - Producto: {producto_negocio.producto_maestro.nombre_comercial} - "
                f"Stock: {cantidad_anterior} → {cantidad_nueva} - Usuario: {user.email}",
                extra={'structured_data': log_data}
            )
            
        except Exception as e:
            critical_logger.error(f"Error logging ajuste stock: {str(e)}")
    
    @staticmethod 
    def log_login_attempt(request, user_email, success=True, failure_reason=""):
        """Registra intentos de login"""
        try:
            log_data = {
                'operation': 'LOGIN_ATTEMPT',
                'timestamp': datetime.now().isoformat(),
                'user_email': user_email,
                'success': success,
                'ip_address': request.META.get('REMOTE_ADDR', 'unknown'),
                'user_agent': request.META.get('HTTP_USER_AGENT', 'unknown'),
                'failure_reason': failure_reason
            }
            
            if success:
                critical_logger.info(
                    f"LOGIN_SUCCESS - Usuario: {user_email} - IP: {log_data['ip_address']}",
                    extra={'structured_data': log_data}
                )
            else:
                critical_logger.warning(
                    f"LOGIN_FAILED - Usuario: {user_email} - Razón: {failure_reason} - IP: {log_data['ip_address']}",
                    extra={'structured_data': log_data}
                )
                
        except Exception as e:
            critical_logger.error(f"Error logging login attempt: {str(e)}")
    
    @staticmethod
    def log_rate_limit_exceeded(request, view_name, limit_type="API"):
        """Registra cuando se excede el rate limiting"""
        try:
            log_data = {
                'operation': 'RATE_LIMIT_EXCEEDED',
                'timestamp': datetime.now().isoformat(),
                'user': {
                    'id': request.user.id if request.user.is_authenticated else None,
                    'email': request.user.email if request.user.is_authenticated else 'anonymous'
                },
                'request': {
                    'view_name': view_name,
                    'limit_type': limit_type,
                    'ip_address': request.META.get('REMOTE_ADDR', 'unknown'),
                    'user_agent': request.META.get('HTTP_USER_AGENT', 'unknown'),
                    'path': request.path,
                    'method': request.method
                }
            }
            
            critical_logger.warning(
                f"RATE_LIMIT_EXCEEDED - Vista: {view_name} - Usuario: {log_data['user']['email']} - IP: {log_data['request']['ip_address']}",
                extra={'structured_data': log_data}
            )
            
        except Exception as e:
            critical_logger.error(f"Error logging rate limit: {str(e)}")
    
    @staticmethod
    def log_security_event(event_type, request, details=None):
        """Registra eventos de seguridad sospechosos"""
        try:
            log_data = {
                'operation': 'SECURITY_EVENT',
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'user': {
                    'id': request.user.id if request.user.is_authenticated else None,
                    'email': request.user.email if request.user.is_authenticated else 'anonymous'
                },
                'request': {
                    'ip_address': request.META.get('REMOTE_ADDR', 'unknown'),
                    'user_agent': request.META.get('HTTP_USER_AGENT', 'unknown'),
                    'path': request.path,
                    'method': request.method
                },
                'details': details or {}
            }
            
            critical_logger.error(
                f"SECURITY_EVENT - Tipo: {event_type} - Usuario: {log_data['user']['email']} - IP: {log_data['request']['ip_address']}",
                extra={'structured_data': log_data}
            )
            
        except Exception as e:
            critical_logger.error(f"Error logging security event: {str(e)}")
    
    @staticmethod
    def log_business_event(event_type, user, negocio, details=None):
        """Registra eventos importantes del negocio"""
        try:
            log_data = {
                'operation': 'BUSINESS_EVENT',
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username
                },
                'negocio': {
                    'id': str(negocio.id),
                    'nombre': negocio.nombre,
                    'tipo': negocio.tipo_negocio.nombre if negocio.tipo_negocio else 'N/A'
                },
                'details': details or {}
            }
            
            critical_logger.info(
                f"BUSINESS_EVENT - Tipo: {event_type} - Negocio: {negocio.nombre} - Usuario: {user.email}",
                extra={'structured_data': log_data}
            )
            
        except Exception as e:
            critical_logger.error(f"Error logging business event: {str(e)}")


# Configuración para el archivo de logs
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '{asctime} [{levelname}] {name} - {message}',
            'style': '{',
        },
        'json': {
            'format': '{"timestamp": "{asctime}", "level": "{levelname}", "logger": "{name}", "message": "{message}"}',
            'style': '{',
        },
    },
    'handlers': {
        'critical_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': settings.BASE_DIR / 'logs' / 'critical_operations.log',
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 5,
            'formatter': 'detailed',
        },
        'security_file': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': settings.BASE_DIR / 'logs' / 'security_events.log',
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 5,
            'formatter': 'json',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'detailed',
        },
    },
    'loggers': {
        'critical_operations': {
            'handlers': ['critical_file', 'console'],
            'level': 'INFO',
            'propagate': False,
        },
        'security_events': {
            'handlers': ['security_file', 'console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}