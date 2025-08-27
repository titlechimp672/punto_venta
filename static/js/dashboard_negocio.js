$(document).ready(function() {
    // Inicialización segura del dashboard
    console.log('Dashboard del negocio iniciado');
    
    // Manejar cards de acción con navegación
    $('.action-card[data-url]').on('click', function(e) {
        e.preventDefault();
        const url = $(this).data('url');
        if (url && url !== '#') {
            window.location.href = url;
        }
    });
    
    // Manejar botones de configuración
    $('[data-action="configure"]').on('click', function(e) {
        e.preventDefault();
        if (typeof showNotification === 'function') {
            showNotification('info', 'Próximamente', 'La configuración del negocio estará disponible pronto');
        } else {
            alert('La configuración del negocio estará disponible pronto');
        }
    });
    
    // Manejar botones de configuración adicionales
    $('[data-action="configure-advanced"]').on('click', function(e) {
        e.preventDefault();
        if (typeof showNotification === 'function') {
            showNotification('info', 'Próximamente', 'La configuración estará disponible pronto');
        } else {
            alert('La configuración estará disponible pronto');
        }
    });
    
    // Agregar efectos hover mejorados con accesibilidad
    $('.action-card').hover(
        function() {
            $(this).attr('aria-expanded', 'true');
        },
        function() {
            $(this).attr('aria-expanded', 'false');
        }
    );
    
    // Navegación por teclado
    $('.action-card').on('keypress', function(e) {
        if (e.which === 13 || e.which === 32) { // Enter o Espacio
            e.preventDefault();
            $(this).click();
        }
    });
});