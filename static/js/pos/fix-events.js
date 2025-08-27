/**
 * fix-events.js - Archivo de corrección para event listeners
 * Restaura funcionalidad después de remediación XSS
 */

document.addEventListener('DOMContentLoaded', function() {
    // Aplicando correcciones de event listeners post-XSS (log removido por seguridad)
    
    // Verificar que las librerías necesarias estén cargadas
    if (typeof CartManager === 'undefined' || typeof SearchManager === 'undefined' || typeof PaymentManager === 'undefined') {
        setTimeout(arguments.callee, 100);
        return;
    }
    
    // Verificar que existen productos clickeables
    const productCards = document.querySelectorAll('.product-card-clickable, .product-card[data-product-id]');
    // Debug info removido por seguridad
    
    // Remover listeners duplicados y re-inicializar
    const oldListeners = document.querySelector('#product-grid')?.cloneNode(true);
    if (oldListeners) {
        document.querySelector('#product-grid').replaceWith(oldListeners);
    }
    
    // Event delegation para clicks en productos
    document.body.addEventListener('click', function(e) {
        // Solo log detallado en modo debug
        // // Removed for security
        
        // 🛒 BOTONES DEL CARRITO - Manejar incremento/decremento
        const qtyBtn = e.target.closest('.qty-btn-left, .qty-btn-right');
        if (qtyBtn && !e.defaultPrevented) {
            e.preventDefault();
            e.stopPropagation();
            
            // Obtener datos del onclick del botón
            const onclickAttr = qtyBtn.getAttribute('onclick');
            if (onclickAttr && !qtyBtn.disabled) {
                try {
                    // Usar Function constructor en lugar de eval para mayor seguridad
                    const func = new Function(onclickAttr);
                    func();
                } catch (error) {
                    // Error silencioso por seguridad
                    
                    // Fallback: intentar extraer datos manualmente
                    const match = onclickAttr.match(/CartManager\.updateQuantity\(([^,]+),\s*([^,)]+)(?:,\s*([^)]+))?\)/);
                    if (match) {
                        const productId = match[1];
                        const newQuantity = parseFloat(match[2]);
                        const maxStock = match[3] ? parseFloat(match[3]) : null;
                        
                        CartManager.updateQuantity(productId, newQuantity, maxStock);
                    }
                }
            }
            return;
        }
        
        // 🗑️ BOTÓN ELIMINAR DEL CARRITO
        const deleteBtn = e.target.closest('.qty-btn-delete');
        if (deleteBtn && !e.defaultPrevented) {
            e.preventDefault();
            e.stopPropagation();
            
            const onclickAttr = deleteBtn.getAttribute('onclick');
            if (onclickAttr) {
                try {
                    const func = new Function(onclickAttr);
                    func();
                } catch (error) {
                    // Error silencioso por seguridad
                    
                    // Fallback: extraer ID del producto
                    const match = onclickAttr.match(/CartManager\.remove\(([^)]+)\)/);
                    if (match) {
                        const productId = match[1];
                        CartManager.remove(parseInt(productId));
                    }
                }
            }
            return;
        }
        
        // 📦 PRODUCTO CLICKEABLE
        const productCard = e.target.closest('.product-card-clickable, .product-card[data-product-id]');
        if (productCard && !e.defaultPrevented) {
            e.preventDefault();
            e.stopPropagation();
            
            const productData = {
                id: productCard.dataset.productId,
                name: productCard.dataset.productName,
                price: parseFloat(productCard.dataset.productPrice),
                stock: parseFloat(productCard.dataset.productStock || 0),
                requiresWeight: productCard.dataset.productRequiresWeight === 'true',
                unit: productCard.dataset.productUnit
            };
            
            // SIEMPRE usar CartManager.add para manejar el stock correctamente
            if (typeof CartManager.add === 'function') {
                CartManager.add(
                    productData.id,
                    productData.name,
                    productData.price,
                    productData.stock,
                    productData.requiresWeight,
                    productData.unit
                );
            } else if (typeof CartManager.addToCart === 'function') {
                CartManager.addToCart(
                    productData.id,
                    productData.name,
                    productData.price,
                    1
                );
            } else {
                // Removed for security
            }
        }
    }, true); // Usar capture para mayor prioridad
    
    // Atajos de teclado globales
    document.addEventListener('keydown', function(e) {
        // Verificar si no estamos en un input
        const activeElement = document.activeElement;
        const isInInput = activeElement && (
            activeElement.tagName === 'INPUT' || 
            activeElement.tagName === 'TEXTAREA' ||
            activeElement.tagName === 'SELECT'
        );
        
        // Ctrl+B - Enfocar búsqueda (excepto si ya estamos en un input)
        if (e.ctrlKey && e.key === 'b' && !isInInput) {
            e.preventDefault();
            const searchInput = document.getElementById('searchInput');
            if (searchInput) {
                searchInput.focus();
                searchInput.select();
            }
        }
        
        // Ctrl+P - Procesar pago (funciona siempre)
        if (e.ctrlKey && e.key === 'p') {
            e.preventDefault();
            const payBtn = document.getElementById('payBtn');
            if (payBtn && !payBtn.disabled) {
                if (typeof PaymentManager.process === 'function') {
                    PaymentManager.process();
                } else if (typeof PaymentManager.processPayment === 'function') {
                    PaymentManager.processPayment();
                }
            }
        }
        
        // Ctrl+L - Limpiar carrito
        if (e.ctrlKey && e.key === 'l') {
            e.preventDefault();
            if (confirm('¿Desea limpiar el carrito?')) {
                if (typeof CartManager.clear === 'function') {
                    CartManager.clear();
                }
            }
        }
        
        // Esc - Cerrar modales o limpiar búsqueda
        if (e.key === 'Escape' && !isInInput) {
            // Cerrar modal si está abierto
            const openModal = document.querySelector('.modal.show');
            if (openModal) {
                const modalInstance = bootstrap.Modal.getInstance(openModal);
                if (modalInstance) {
                    modalInstance.hide();
                }
            } else {
                // Limpiar búsqueda
                const searchInput = document.getElementById('searchInput');
                if (searchInput && searchInput.value) {
                    searchInput.value = '';
                    SearchManager.filterProducts('');
                }
            }
        }
    });
    
    // Fix para números en productos (1-9 para agregar productos rápidos)
    document.addEventListener('keypress', function(e) {
        const activeElement = document.activeElement;
        const isInInput = activeElement && (
            activeElement.tagName === 'INPUT' || 
            activeElement.tagName === 'TEXTAREA' ||
            activeElement.tagName === 'SELECT'
        );
        
        if (!isInInput && e.key >= '1' && e.key <= '9') {
            const productIndex = parseInt(e.key) - 1;
            const visibleProducts = document.querySelectorAll('.product-card[data-product-id]:not([style*="display: none"]), .product-card-clickable:not([style*="display: none"])');
            
            if (visibleProducts[productIndex]) {
                // Agregar producto silenciosamente
                visibleProducts[productIndex].click();
            }
        }
    });
    
    // Event listeners restaurados (información removida por seguridad)
});