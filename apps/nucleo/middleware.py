"""
Middleware de seguridad para headers CSP y otros headers seguros
"""

from django.conf import settings


class SecurityHeadersMiddleware:
    """
    Middleware que añade headers de seguridad básicos
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        response = self.get_response(request)
        
        # Content Security Policy básico
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "  # Permitir jQuery inline temporalmente
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "connect-src 'self';"
        )
        response['Content-Security-Policy'] = csp
        
        # Otros headers de seguridad
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Evitar caché en modo DEBUG
        if settings.DEBUG:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response