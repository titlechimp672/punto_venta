/**
 * utils.js - Utilidades y funciones auxiliares
 * Sistema POS - Punto de Venta  
 */

const Utils = {
    /**
     * Obtener cookie por nombre (para CSRF token)
     * @param {string} name - Nombre de la cookie
     * @returns {string|null} Valor de la cookie o null
     */
    getCookie: function(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    },
    
    /**
     * Formatear número como moneda
     * @param {number} amount - Cantidad a formatear
     * @returns {string} Cantidad formateada
     */
    formatCurrency: function(amount) {
        return `$${amount.toFixed(2)}`;
    },
    
    /**
     * Debounce para funciones
     * @param {Function} func - Función a ejecutar
     * @param {number} wait - Tiempo de espera en ms
     * @returns {Function} Función con debounce
     */
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    /**
     * Validar entrada numérica
     * @param {string} value - Valor a validar
     * @param {number} min - Valor mínimo
     * @param {number} max - Valor máximo
     * @returns {boolean} True si es válido
     */
    isValidNumber: function(value, min = 0, max = Infinity) {
        const num = parseFloat(value);
        return !isNaN(num) && num >= min && num <= max;
    }
};

// Manejador de UI y notificaciones
const UIManager = {
    /**
     * Mostrar advertencia de stock
     * @param {string} productName - Nombre del producto
     * @param {number} stock - Stock disponible
     */
    showStockWarning: function(productName, stock) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'warning',
                title: 'Stock insuficiente',
                text: `Solo hay ${stock} unidades disponibles de ${productName}`,
                toast: true,
                position: 'top-end',
                showConfirmButton: false,
                timer: 3000,
                backdrop: false  // SIN backdrop para evitar el fondo gris
            });
        } else {
            alert(`Stock insuficiente: Solo hay ${stock} unidades de ${productName}`);
        }
    },
    
    /**
     * Mostrar mensaje de éxito
     * @param {object} data - Datos de la venta completada
     * @param {Function} callback - Función a ejecutar después del mensaje
     */
    showSuccess: function(data, callback) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'success',
                title: '¡Venta completada!',
                html: `
                    <p>Folio: <strong>${data.folio}</strong></p>
                    <p>Total: <strong>$${data.total.toFixed(2)}</strong></p>
                    <p>Cambio: <strong>$${data.cambio.toFixed(2)}</strong></p>
                `,
                timer: 2500,
                showConfirmButton: false,
                allowOutsideClick: false,  // FALSE porque backdrop es false
                allowEscapeKey: true,
                backdrop: false,  // SIN backdrop para evitar el fondo gris
                customClass: {
                    popup: 'success-popup-no-backdrop'
                },
                willClose: () => {
                    // Ejecutar limpieza cuando el modal esté por cerrarse
                    // Removed for security
                }
            }).then(() => {
                // Ejecutar callback directamente sin limpiezas complejas
                if (callback && typeof callback === 'function') {
                    callback();
                }
            });
        } else {
            alert(`Venta completada\nFolio: ${data.folio}\nTotal: $${data.total.toFixed(2)}\nCambio: $${data.cambio.toFixed(2)}`);
            // Ejecutar callback también para fallback
            if (callback && typeof callback === 'function') {
                callback();
            }
        }
    },
    
    /**
     * Mostrar mensaje de error
     * @param {string} message - Mensaje de error
     */
    showError: function(message) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'error',
                title: 'Error',
                text: message,
                confirmButtonText: 'Entendido',
                backdrop: false  // SIN backdrop para evitar el fondo gris
            });
        } else {
            alert(`Error: ${message}`);
        }
    },
    
    /**
     * Mostrar mensaje de advertencia
     * @param {string} message - Mensaje de advertencia
     */
    showWarning: function(message) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'warning',
                title: 'Atención',
                text: message,
                confirmButtonText: 'OK',
                backdrop: false  // SIN backdrop para evitar el fondo gris
            });
        } else {
            alert(message);
        }
    },
    
    /**
     * Mostrar loader de carga
     * @param {string} message - Mensaje mientras carga
     */
    showLoading: function(message = 'Procesando...') {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                title: message,
                text: 'Por favor espere',
                allowOutsideClick: false,
                showConfirmButton: false,
                backdrop: false,  // SIN backdrop para evitar el fondo gris
                willOpen: () => {
                    Swal.showLoading();
                }
            });
        }
    },
    
    /**
     * Cerrar loader
     */
    hideLoading: function() {
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
    },
    
    /**
     * Limpiar estado de aria-hidden después de SweetAlert
     */
    cleanAriaHidden: function() {
        // Removed for security
        
        // Limpiar aria-hidden de elementos que SweetAlert puede haber modificado
        const elementsWithAriaHidden = document.querySelectorAll('[aria-hidden="true"]');
        elementsWithAriaHidden.forEach(element => {
            // Solo limpiar wrappers y elementos principales, no elementos internos de componentes
            if (element.classList.contains('wrapper') || 
                element.classList.contains('pos-container') ||
                element.classList.contains('main-content') ||
                element.tagName === 'MAIN') {
                element.removeAttribute('aria-hidden');
                // Removed for security
            }
        });
        
        // Limpiar cualquier contenedor o backdrop de SweetAlert que pueda quedar
        const sweetAlertSelectors = [
            '.swal2-container', 
            '.swal2-backdrop-show', 
            '.swal2-backdrop', 
            '.swal2-modal',
            '.swal2-popup',
            '[class*="swal2"]'
        ];
        
        sweetAlertSelectors.forEach(selector => {
            const elements = document.querySelectorAll(selector);
            elements.forEach(element => {
                if (element.parentNode) {
                    // Removed for security
                    element.remove();
                }
            });
        });
        
        // Limpiar todas las clases relacionadas con SweetAlert del body (verificar que body exista)
        if (document.body) {
            const bodyClasses = ['swal2-shown', 'swal2-height-auto', 'swal2-no-backdrop', 'swal2-toast-shown', 'swal2-toast-column'];
            bodyClasses.forEach(className => {
                if (document.body.classList && document.body.classList.contains(className)) {
                    document.body.classList.remove(className);
                    // Removed for security
                }
            });
        }
        
        // Restaurar estilos del body que SweetAlert puede haber modificado (verificar que body exista)
        if (document.body && document.body.style) {
            document.body.style.removeProperty('overflow');
            document.body.style.removeProperty('padding-right');
            document.body.style.removeProperty('margin-right');
        }
        
        // Removed for security
    },
    
    /**
     * Limpieza SELECTIVA de SweetAlert - elimina solo elementos seguros
     */
    selectiveCleanSweetAlert: function() {
        // Removed for security
        
        // Repetir limpieza varias veces con pequeños intervalos
        for (let i = 0; i < 3; i++) {
            setTimeout(() => {
                // Removed for security
                
                // Lista de selectores específicos de SweetAlert
                const swalSelectors = [
                    '.swal2-container',
                    '.swal2-backdrop',
                    '.swal2-backdrop-show', 
                    '.swal2-backdrop-hide',
                    '.swal2-modal',
                    '.swal2-popup',
                    '.swal2-overlay',
                    '#swal2-title',
                    '#swal2-content',
                    '[id*="swal2"]'
                ];
                
                swalSelectors.forEach(selector => {
                    const elements = document.querySelectorAll(selector);
                    elements.forEach(element => {
                        // NO eliminar html, body, o elementos esenciales
                        if (element.tagName !== 'HTML' && 
                            element.tagName !== 'BODY' && 
                            element.tagName !== 'HEAD' &&
                            !element.contains(document.getElementById('searchInput'))) {
                            
                            // Removed for security
                            if (element.parentNode) {
                                element.remove();
                            }
                        }
                    });
                });
                
                // Solo limpiar clases de SweetAlert del body y html (NO remover los elementos)
                if (document.body && document.body.classList) {
                    const swalClassesToRemove = ['swal2-shown', 'swal2-height-auto', 'swal2-no-backdrop'];
                    swalClassesToRemove.forEach(className => {
                        document.body.classList.remove(className);
                    });
                }
                
                if (document.documentElement && document.documentElement.classList) {
                    const swalClassesToRemove = ['swal2-shown', 'swal2-height-auto', 'swal2-no-backdrop'];
                    swalClassesToRemove.forEach(className => {
                        document.documentElement.classList.remove(className);
                    });
                }
                
                // Limpiar estilos específicos de SweetAlert (con verificación segura)
                if (document.body && document.body.style) {
                    if (document.body.style.overflow === 'hidden') {
                        document.body.style.overflow = '';
                    }
                    if (document.body.style.paddingRight) {
                        document.body.style.paddingRight = '';
                    }
                }
                
                if (i === 2) {
                    // Removed for security
                }
            }, i * 150);
        }
    },
    
    /**
     * Inicializar tooltips de Bootstrap
     */
    initTooltips: function() {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    },
    
    /**
     * Mostrar notificación simple tipo toast
     * @param {string} message - Mensaje a mostrar
     * @param {string} type - Tipo: 'success', 'warning', 'error', 'info'
     */
    showNotification: function(message, type = 'info') {
        // Crear toast Bootstrap simple
        const toast = document.createElement('div');
        toast.className = `alert alert-${type === 'error' ? 'danger' : type} position-fixed top-0 end-0 m-3`;
        toast.style.zIndex = '9999';
        toast.style.minWidth = '300px';
        toast.innerHTML = `
            <i class="bi bi-${type === 'success' ? 'check-circle' : type === 'error' ? 'x-circle' : type === 'warning' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
            ${message}
        `;
        
        document.body.appendChild(toast);
        
        // Auto-eliminar después de 3 segundos
        setTimeout(() => {
            if (toast.parentNode) {
                toast.remove();
            }
        }, 3000);
    }
};

// Manejador de atajos de teclado
const KeyboardManager = {
    /**
     * Inicializar atajos de teclado
     */
    init: function() {
        document.addEventListener('keydown', this.handleKeydown.bind(this));
    },
    
    /**
     * Manejar eventos de teclado
     * @param {KeyboardEvent} e - Evento de teclado
     */
    handleKeydown: function(e) {
        const searchInput = document.getElementById('searchInput');
        const isSearchFocused = document.activeElement === searchInput;
        
        // Ctrl + B - Enfocar búsqueda
        if (e.ctrlKey && e.key === 'b') {
            e.preventDefault();
            SearchManager.focusInput();
            return false;
        }
        
        // Ctrl + P - Procesar pago
        if (e.ctrlKey && e.key === 'p') {
            e.preventDefault();
            const payBtn = document.getElementById('payBtn');
            if (payBtn && !payBtn.disabled) {
                PaymentManager.process();
            }
            return false;
        }
        
        // Ctrl + L - Limpiar carrito
        if (e.ctrlKey && e.key === 'l') {
            e.preventDefault();
            if (confirm('¿Desea limpiar el carrito?')) {
                CartManager.clear();
            }
            return false;
        }
        
        // Tab - Navegación entre productos
        if (e.key === 'Tab' && isSearchFocused && SearchManager.filteredProducts.length > 0) {
            e.preventDefault();
            searchInput.blur();
            SearchManager.highlightProduct(0);
            return false;
        }
        
        // Tab continuo entre productos
        if (e.key === 'Tab' && !isSearchFocused && 
            SearchManager.filteredProducts.length > 0 && 
            SearchManager.selectedProductIndex >= 0) {
            
            e.preventDefault();
            let nextIndex = SearchManager.selectedProductIndex + 1;
            if (nextIndex >= SearchManager.filteredProducts.length) {
                nextIndex = 0; // Ciclo
            }
            SearchManager.highlightProduct(nextIndex);
            return false;
        }
        
        // Enter - Agregar producto seleccionado
        if (SearchManager.selectedProductIndex >= 0) {
            if (e.key === 'Enter') {
                e.preventDefault();
                SearchManager.addSelectedProduct();
                setTimeout(() => {
                    SearchManager.focusInput();
                    SearchManager.selectedProductIndex = -1;
                    SearchManager.filteredProducts.forEach(p => p.element.classList.remove('selected'));
                }, 100);
            } else if (e.key === 'Escape') {
                e.preventDefault();
                SearchManager.focusInput();
                SearchManager.selectedProductIndex = -1;
                SearchManager.filteredProducts.forEach(p => p.element.classList.remove('selected'));
            }
        }
        
        // Enter en búsqueda - Buscar o agregar primer resultado
        if (e.key === 'Enter' && isSearchFocused) {
            e.preventDefault();
            const searchTerm = searchInput.value.trim();
            
            if (searchTerm) {
                if (SearchManager.filteredProducts.length > 0) {
                    SearchManager.filteredProducts[0].element.click();
                    SearchManager.clear();
                } else {
                    // Buscar por código exacto
                    if (!SearchManager.searchByCode(searchTerm)) {
                        // Mostrar error visual
                        searchInput.style.borderColor = '#ef4444';
                        setTimeout(() => {
                            searchInput.style.borderColor = '';
                        }, 1000);
                    } else {
                        SearchManager.clear();
                    }
                }
            }
        }
    }
};

// Exportar para uso global
window.Utils = Utils;
window.UIManager = UIManager;
window.KeyboardManager = KeyboardManager;
window.showNotification = UIManager.showNotification; // Alias global para compatibilidad