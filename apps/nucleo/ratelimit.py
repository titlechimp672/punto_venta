"""
Rate limiting middleware y decoradores para APIs críticas
Implementa throttling en endpoints de venta y inventario
"""

import time
from django.core.cache import cache
from django.http import JsonResponse
from functools import wraps
from django.conf import settings


class RateLimitMixin:
    """
    Mixin para vistas que necesitan rate limiting
    """
    # Configuración por defecto - puede ser sobrescrita por cada vista
    rate_limit_key = None
    rate_limit_requests = 10  # requests permitidos
    rate_limit_window = 60   # ventana de tiempo en segundos
    rate_limit_message = "Demasiadas solicitudes. Intente más tarde."
    
    def get_rate_limit_key(self, request):
        """Genera clave única para el rate limiting"""
        if self.rate_limit_key:
            return self.rate_limit_key
            
        # Generar clave basada en usuario + IP + vista
        user_id = request.user.id if request.user.is_authenticated else 'anon'
        ip = self.get_client_ip(request)
        view_name = self.__class__.__name__
        
        return f"rate_limit:{view_name}:{user_id}:{ip}"
    
    def get_client_ip(self, request):
        """Obtiene IP del cliente considerando proxies"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_rate_limited(self, request):
        """
        Verifica si la solicitud debe ser limitada
        Retorna (is_limited, remaining_requests, reset_time)
        """
        cache_key = self.get_rate_limit_key(request)
        current_time = int(time.time())
        window_start = current_time - self.rate_limit_window
        
        # Obtener requests en la ventana actual
        requests_data = cache.get(cache_key, [])
        
        # Filtrar requests dentro de la ventana
        valid_requests = [req_time for req_time in requests_data if req_time > window_start]
        
        # Verificar si excede el límite
        if len(valid_requests) >= self.rate_limit_requests:
            oldest_request = min(valid_requests) if valid_requests else current_time
            reset_time = oldest_request + self.rate_limit_window
            return True, 0, reset_time
        
        # Agregar la solicitud actual
        valid_requests.append(current_time)
        
        # Actualizar caché
        cache.set(cache_key, valid_requests, self.rate_limit_window + 10)
        
        remaining = self.rate_limit_requests - len(valid_requests)
        reset_time = current_time + self.rate_limit_window
        
        return False, remaining, reset_time
    
    def dispatch(self, request, *args, **kwargs):
        """Override dispatch para aplicar rate limiting"""
        # Verificar rate limiting
        is_limited, remaining, reset_time = self.is_rate_limited(request)
        
        if is_limited:
            response_data = {
                'success': False,
                'message': self.rate_limit_message,
                'rate_limit': {
                    'exceeded': True,
                    'remaining': remaining,
                    'reset_time': reset_time,
                    'retry_after': reset_time - int(time.time())
                }
            }
            
            response = JsonResponse(response_data, status=429)
            response['Retry-After'] = str(reset_time - int(time.time()))
            response['X-RateLimit-Limit'] = str(self.rate_limit_requests)
            response['X-RateLimit-Remaining'] = str(remaining)
            response['X-RateLimit-Reset'] = str(reset_time)
            
            return response
        
        # Agregar headers informativos
        response = super().dispatch(request, *args, **kwargs)
        
        if hasattr(response, '__setitem__'):  # Es un HttpResponse
            response['X-RateLimit-Limit'] = str(self.rate_limit_requests)
            response['X-RateLimit-Remaining'] = str(remaining)
            response['X-RateLimit-Reset'] = str(reset_time)
        
        return response


def rate_limit(requests=10, window=60, key_func=None, message=None):
    """
    Decorador para rate limiting en funciones/métodos
    
    Args:
        requests: Número de requests permitidos
        window: Ventana de tiempo en segundos
        key_func: Función para generar clave personalizada
        message: Mensaje personalizado de error
    """
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            # Generar clave
            if key_func:
                cache_key = key_func(request, *args, **kwargs)
            else:
                user_id = request.user.id if request.user.is_authenticated else 'anon'
                ip = request.META.get('REMOTE_ADDR', 'unknown')
                func_name = func.__name__
                cache_key = f"rate_limit:{func_name}:{user_id}:{ip}"
            
            current_time = int(time.time())
            window_start = current_time - window
            
            # Obtener requests en ventana
            requests_data = cache.get(cache_key, [])
            valid_requests = [req_time for req_time in requests_data if req_time > window_start]
            
            # Verificar límite
            if len(valid_requests) >= requests:
                error_message = message or "Demasiadas solicitudes. Intente más tarde."
                oldest_request = min(valid_requests) if valid_requests else current_time
                reset_time = oldest_request + window
                
                return JsonResponse({
                    'success': False,
                    'message': error_message,
                    'rate_limit': {
                        'exceeded': True,
                        'remaining': 0,
                        'reset_time': reset_time,
                        'retry_after': reset_time - current_time
                    }
                }, status=429)
            
            # Registrar solicitud
            valid_requests.append(current_time)
            cache.set(cache_key, valid_requests, window + 10)
            
            return func(request, *args, **kwargs)
        return wrapper
    return decorator


# Configuraciones específicas por tipo de API

class VentasRateLimit(RateLimitMixin):
    """Rate limiting específico para APIs de venta"""
    rate_limit_requests = 5   # 5 ventas por minuto máximo
    rate_limit_window = 60
    rate_limit_message = "Límite de ventas por minuto excedido. Espere antes de procesar otra venta."


class InventarioRateLimit(RateLimitMixin):
    """Rate limiting específico para APIs de inventario"""
    rate_limit_requests = 20  # 20 ajustes por minuto
    rate_limit_window = 60
    rate_limit_message = "Límite de ajustes de inventario excedido. Espere antes de realizar más cambios."


class BusquedaRateLimit(RateLimitMixin):
    """Rate limiting para APIs de búsqueda"""
    rate_limit_requests = 30  # 30 búsquedas por minuto
    rate_limit_window = 60
    rate_limit_message = "Límite de búsquedas excedido. Espere antes de realizar más consultas."