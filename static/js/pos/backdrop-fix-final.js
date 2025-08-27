/**
 * backdrop-fix-final.js - Solución definitiva para el fondo gris de SweetAlert
 * Este script se ejecuta al final para asegurar que TODOS los modales SweetAlert usen backdrop: false
 */

(function() {
    'use strict';
    
    // Removed for security
    
    // Esperar a que SweetAlert esté disponible
    if (typeof Swal !== 'undefined') {
        // Interceptar y modificar todas las llamadas a Swal.fire()
        const originalSwalFire = Swal.fire;
        
        Swal.fire = function(options) {
            // Si se pasa un objeto de configuración, asegurar que backdrop sea false
            if (typeof options === 'object' && options !== null) {
                options.backdrop = false;
                // Removed for security
            }
            
            // Si se pasan argumentos separados (title, text, icon), convertir a objeto
            if (typeof options === 'string') {
                const title = arguments[0];
                const text = arguments[1] || '';
                const icon = arguments[2] || 'info';
                
                options = {
                    title: title,
                    text: text,
                    icon: icon,
                    backdrop: false
                };
                
                // Removed for security
            }
            
            // Llamar al método original con las opciones modificadas
            return originalSwalFire.call(this, options);
        };
        
        // Copiar todas las propiedades estáticas del SweetAlert original
        Object.keys(originalSwalFire).forEach(key => {
            if (typeof originalSwalFire[key] !== 'undefined') {
                Swal.fire[key] = originalSwalFire[key];
            }
        });
        
        // Removed for security
        
    } else {
        // Removed for security
    }
    
    // También agregar limpieza adicional para cualquier backdrop que pueda quedar
    const cleanupBackdrop = function() {
        // Buscar y eliminar cualquier backdrop de SweetAlert que pueda existir
        const backdrops = document.querySelectorAll('.swal2-backdrop, .swal2-backdrop-show, .swal2-backdrop-hide');
        backdrops.forEach(backdrop => {
            if (backdrop && backdrop.parentNode) {
                // Removed for security
                backdrop.remove();
            }
        });
        
        // Limpiar clases del body relacionadas con SweetAlert backdrop
        if (document.body) {
            const classesToRemove = ['swal2-backdrop-show', 'swal2-backdrop-hide'];
            classesToRemove.forEach(className => {
                if (document.body.classList.contains(className)) {
                    document.body.classList.remove(className);
                    // Removed for security
                }
            });
        }
    };
    
    // Ejecutar limpieza inicial
    cleanupBackdrop();
    
    // Ejecutar limpieza periódica cada segundo durante los primeros 10 segundos
    let cleanupCount = 0;
    const cleanupInterval = setInterval(() => {
        cleanupBackdrop();
        cleanupCount++;
        
        if (cleanupCount >= 10) {
            clearInterval(cleanupInterval);
            // Removed for security
        }
    }, 1000);
    
    // Observar cambios en el DOM para limpiar backdrops que puedan aparecer
    if (window.MutationObserver) {
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        // Si se agrega un backdrop de SweetAlert, eliminarlo inmediatamente
                        if (node.classList && node.classList.contains('swal2-backdrop')) {
                            // Removed for security
                            node.remove();
                        }
                        
                        // También buscar en hijos del nodo agregado
                        const childBackdrops = node.querySelectorAll && node.querySelectorAll('.swal2-backdrop');
                        if (childBackdrops) {
                            childBackdrops.forEach(childBackdrop => {
                                // Removed for security
                                childBackdrop.remove();
                            });
                        }
                    }
                });
            });
        });
        
        // Observar todo el documento
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
        
        // Removed for security
    }
    
    // Removed for security
})();