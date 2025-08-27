/**
 * main.js - Archivo principal del sistema POS
 * Inicialización y configuración de eventos
 */

// Configuración global
const POSConfig = {
    searchDebounceTime: 200,
    tooltipsEnabled: true,
    autoFocusSearch: true,
    negocioId: null
};

/**
 * Función principal de inicialización
 */
function initializePOS() {
    // Inicialización silenciosa por seguridad
    
    // Configurar ID del negocio
    POSConfig.negocioId = extractNegocioId();
    
    // Inicializar manejadores
    initializeEventListeners();
    KeyboardManager.init();
    
    // Inicializar UI
    if (POSConfig.tooltipsEnabled) {
        UIManager.initTooltips();
    }
    
    // Enfocar búsqueda al cargar
    if (POSConfig.autoFocusSearch) {
        SearchManager.focusInput();
    }
    
    // Cargar carrito guardado (si existe en localStorage)
    loadSavedCart();
    
    // Sistema inicializado (log removido por seguridad)
}

/**
 * Extraer ID del negocio de la URL
 */
function extractNegocioId() {
    const urlParts = window.location.pathname.split('/');
    const negocioIndex = urlParts.indexOf('negocio');
    if (negocioIndex !== -1 && urlParts[negocioIndex + 1]) {
        return urlParts[negocioIndex + 1];
    }
    return null;
}

/**
 * Inicializar event listeners
 */
function initializeEventListeners() {
    // Inicializando event listeners (log removido por seguridad)
    
    // Event listener único para todos los clicks
    document.addEventListener('click', function(e) {
        // Solo log en modo debug
        // // Removed for security
        
        // Click en productos para agregar al carrito
        const productCard = e.target.closest('.product-card-clickable, .product-card[data-product-id]');
        if (productCard) {
            e.preventDefault();
            e.stopPropagation();
            // Click en producto (log removido por seguridad)
            
            const productId = productCard.dataset.productId;
            const productName = productCard.dataset.productName;
            const productPrice = parseFloat(productCard.dataset.productPrice);
            const productStock = parseFloat(productCard.dataset.productStock || 0);
            const requiresWeight = productCard.dataset.productRequiresWeight === 'true';
            const unit = productCard.dataset.productUnit;
            
            if (requiresWeight) {
                // Abrir modal para productos a granel
                BulkProductManager.open({
                    id: productId,
                    name: productName,
                    price: productPrice,
                    stock: productStock,
                    unit: unit
                });
            } else {
                // Agregar directamente al carrito
                CartManager.add(productId, productName, productPrice, productStock, false, unit);
            }
            return;
        }
        
        // Botón de búsqueda
        if (e.target.closest('[data-action="search"]')) {
            e.preventDefault();
            const searchInput = document.getElementById('searchInput');
            if (searchInput) {
                SearchManager.filterProducts(searchInput.value);
            }
            return;
        }
        
        // Filtros de categoría
        const categoryBtn = e.target.closest('.category-filter-btn');
        if (categoryBtn) {
            e.preventDefault();
            const category = categoryBtn.dataset.category;
            
            // Remover clase active de otros botones
            document.querySelectorAll('.category-filter-btn').forEach(b => {
                b.classList.remove('active');
            });
            
            // Agregar clase active al botón clickeado
            categoryBtn.classList.add('active');
            
            // Filtrar productos por categoría
            SearchManager.filterByCategory(category);
            return;
        }
        
        // Botón procesar pago
        if (e.target.closest('[data-action="process-payment"]')) {
            e.preventDefault();
            PaymentManager.process();
            return;
        }
        
        // Botones de cantidades rápidas
        const quickAmountBtn = e.target.closest('.quick-amount-btn');
        if (quickAmountBtn) {
            e.preventDefault();
            const amount = parseFloat(quickAmountBtn.dataset.amount);
            PaymentManager.setAmount(amount);
            return;
        }
        
        // Botón cantidad exacta
        if (e.target.closest('[data-action="set-exact-amount"]')) {
            e.preventDefault();
            PaymentManager.setExactAmount();
            return;
        }
        
        // Botón completar pago
        if (e.target.closest('[data-action="complete-payment"]')) {
            e.preventDefault();
            PaymentManager.complete();
            return;
        }
    });
    
    // Búsqueda de productos
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        // Usar debounce para mejorar performance
        const debouncedSearch = Utils.debounce(function(e) {
            SearchManager.filterProducts(e.target.value);
        }, POSConfig.searchDebounceTime);
        
        searchInput.addEventListener('input', debouncedSearch);
    }
    
    // Modal de productos a granel
    const weightInput = document.getElementById('productWeight');
    if (weightInput) {
        weightInput.addEventListener('input', function() {
            BulkProductManager.updatePreview();
        });
        
        weightInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                const addButton = document.getElementById('addBulkProduct');
                if (addButton && !addButton.disabled) {
                    addButton.click();
                }
            }
        });
    }
    
    const addBulkButton = document.getElementById('addBulkProduct');
    if (addBulkButton) {
        addBulkButton.addEventListener('click', function() {
            BulkProductManager.addToCart();
        });
    }
    
    
    // Modal de cobro
    const dineroRecibidoInput = document.getElementById('dineroRecibido');
    if (dineroRecibidoInput) {
        dineroRecibidoInput.addEventListener('input', function() {
            PaymentManager.calculateChange();
        });
        
        dineroRecibidoInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                const btnCompletar = document.getElementById('btnCompletarVenta');
                if (btnCompletar && !btnCompletar.disabled) {
                    PaymentManager.complete();
                }
            }
        });
    }
    
    const metodoPagoSelect = document.getElementById('metodoPago');
    if (metodoPagoSelect) {
        metodoPagoSelect.addEventListener('change', function() {
            PaymentManager.togglePaymentMethod();
        });
    }
    
    const btnCompletarVenta = document.getElementById('btnCompletarVenta');
    if (btnCompletarVenta) {
        btnCompletarVenta.addEventListener('click', function() {
            PaymentManager.complete();
        });
    }
    
    // Enter global en modal de cobro
    const modalCobro = document.getElementById('modalCobro');
    if (modalCobro) {
        modalCobro.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                const btnCompletar = document.getElementById('btnCompletarVenta');
                if (btnCompletar && !btnCompletar.disabled) {
                    e.preventDefault();
                    PaymentManager.complete();
                }
            }
        });
    }
    
    // Event listeners para modal de venta de emergencia
    const emergencyPriceInput = document.getElementById('emergencyPrice');
    if (emergencyPriceInput) {
        emergencyPriceInput.addEventListener('input', function() {
            EmergencySaleManager.updatePreview();
        });
    }
    
    const emergencyQuantityInput = document.getElementById('emergencyQuantity');
    if (emergencyQuantityInput) {
        emergencyQuantityInput.addEventListener('input', function() {
            EmergencySaleManager.updatePreview();
        });
    }
    
    const addEmergencyProductBtn = document.getElementById('addEmergencyProduct');
    if (addEmergencyProductBtn) {
        addEmergencyProductBtn.addEventListener('click', function() {
            EmergencySaleManager.processEmergencySale();
        });
    }
}

/**
 * Cargar carrito guardado de localStorage
 */
function loadSavedCart() {
    try {
        const savedCart = localStorage.getItem('posCart');
        if (savedCart) {
            const cartData = JSON.parse(savedCart);
            if (cartData && Array.isArray(cartData)) {
                // Validar que los productos del carrito existan en el DOM actual
                const validItems = cartData.filter(item => {
                    const productCard = document.querySelector(`[data-product-id="${item.id}"]`);
                    return productCard !== null;
                });
                
                // Si se filtraron items, actualizar localStorage
                if (validItems.length !== cartData.length) {
                    const removedCount = cartData.length - validItems.length;
                    if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
                        UIManager.showNotification(
                            `Se eliminaron ${removedCount} productos obsoletos del carrito`, 
                            'warning'
                        );
                    }
                    localStorage.setItem('posCart', JSON.stringify(validItems));
                }
                
                CartManager.items = validItems;
                CartManager.updateDisplay();
            }
        }
    } catch (error) {
        // Si hay error, limpiar localStorage corrupto
        localStorage.removeItem('posCart');
        CartManager.items = [];
        CartManager.updateDisplay();
    }
}

/**
 * Guardar carrito en localStorage
 */
function saveCart() {
    try {
        localStorage.setItem('posCart', JSON.stringify(CartManager.items));
    } catch (error) {
        // Removed for security
    }
}

/**
 * Auto-guardar carrito cada vez que se actualiza
 */
const originalUpdateDisplay = CartManager.updateDisplay;
CartManager.updateDisplay = function() {
    originalUpdateDisplay.call(this);
    saveCart();
};

// Funciones globales para compatibilidad con onclick en HTML
window.addToCart = function(productId, productName, productPrice, stock, requiresWeighing, unit) {
    CartManager.add(productId, productName, productPrice, stock, requiresWeighing, unit);
};

window.filterByCategory = function(categoryId) {
    SearchManager.filterByCategory(categoryId);
};

window.processPayment = function() {
    PaymentManager.process();
};

window.setDineroRecibido = function(cantidad) {
    PaymentManager.setAmount(cantidad);
};

window.setDineroExacto = function() {
    PaymentManager.setExactAmount();
};

window.searchProducts = function() {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        SearchManager.filterProducts(searchInput.value);
    }
};

// Inicializar cuando el DOM esté listo
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializePOS);
} else {
    // DOM ya está cargado
    initializePOS();
}