/**
 * fix-stock.js - Correcciones para manejo de stock y búsqueda
 * Soluciona problemas con productos sin stock y búsquedas
 */

// Ejecutar lo más pronto posible, no esperar al load completo
(function() {
    // Aplicando correcciones de stock y búsqueda
    
    // NO override aquí, se hace en emergency-fix.js
    
    // Fix para el BulkProductManager cuando no hay stock
    if (typeof BulkProductManager !== 'undefined') {
        const originalOpen = BulkProductManager.open;
        
        BulkProductManager.open = function(productData) {
            // Si productData es un objeto con propiedades
            if (typeof productData === 'object' && productData !== null) {
                this.currentProduct = productData;
            } else {
                // Si se pasaron parámetros individuales (compatibilidad)
                this.currentProduct = {
                    id: arguments[0],
                    name: arguments[1],
                    price: arguments[2],
                    unit: arguments[3],
                    stock: arguments[4]
                };
            }
            
            // Verificar que tenemos los datos necesarios
            if (!this.currentProduct || !this.currentProduct.price) {
                // Removed for security
                return;
            }
            
            // Actualizar modal y mostrar
            this.updateModalInfo();
            
            const modal = document.getElementById('modalBulkProduct');
            if (modal) {
                const bsModal = new bootstrap.Modal(modal, {
                    backdrop: false,  // 🚫 Sin backdrop para evitar fondo gris
                    keyboard: true    // Permitir cerrar con Escape
                });
                bsModal.show();
                
                // Focus en el input de peso
                setTimeout(() => {
                    const weightInput = document.getElementById('productWeight');
                    if (weightInput) {
                        weightInput.value = '';
                        weightInput.focus();
                    }
                }, 300);
            }
        };
    }
    
    // Fix para búsqueda que no agrega productos
    if (typeof SearchManager !== 'undefined' && SearchManager.addSelectedProduct) {
        const originalAddSelected = SearchManager.addSelectedProduct;
        
        SearchManager.addSelectedProduct = function() {
            
            if (this.selectedProductIndex >= 0 && this.filteredProducts[this.selectedProductIndex]) {
                const product = this.filteredProducts[this.selectedProductIndex];
                if (product.element) {
                    // Simular click en el producto
                    product.element.click();
                }
            }
        };
    }
})();

// También agregar event listeners para botones que están con onclick inline
document.addEventListener('DOMContentLoaded', function() {
    
    // Event listener para botones de eliminar del carrito
    document.addEventListener('click', function(e) {
        // Botón eliminar del carrito
        if (e.target.closest('.qty-btn-delete')) {
            e.preventDefault();
            const btn = e.target.closest('.qty-btn-delete');
            // Extraer el ID del producto del onclick o buscar en el DOM
            const cartItem = btn.closest('.cart-item');
            if (cartItem) {
                // Buscar el product ID desde el input o desde el onclick
                const onclickAttr = btn.getAttribute('onclick');
                if (onclickAttr) {
                    const match = onclickAttr.match(/CartManager\.remove\((\d+)\)/);
                    if (match && match[1]) {
                        const productId = match[1];
                        if (typeof CartManager !== 'undefined' && CartManager.remove) {
                            CartManager.remove(productId);
                        }
                    }
                }
            }
        }
        
        // Botones de cantidad + y -
        if (e.target.closest('.qty-btn-left, .qty-btn-right')) {
            const btn = e.target.closest('.qty-btn-left, .qty-btn-right');
            const onclickAttr = btn.getAttribute('onclick');
            if (onclickAttr && !btn.disabled) {
                // Ejecutar el onclick si existe
                try {
                    eval(onclickAttr);
                } catch (error) {
                    // Removed for security
                }
            }
        }
    });
});