/**
 * fix-critical.js - Corrección crítica para funcionalidad POS
 * Este archivo debe cargarse DESPUÉS de todos los demás scripts
 */

// Esperar a que TODO esté cargado
window.addEventListener('load', function() {
    // Iniciando corrección crítica de funcionalidad POS
    
    // Verificar dependencias
    if (typeof CartManager === 'undefined') {
        return;
    }
    
    // Función helper para agregar al carrito
    function agregarAlCarrito(productId, productName, productPrice, productStock, requiresWeight, unit) {
        // Intentar diferentes métodos según lo que esté disponible
        if (typeof CartManager.add === 'function') {
            CartManager.add(productId, productName, productPrice, productStock, requiresWeight || false, unit || 'PZA');
        } else if (typeof CartManager.addToCart === 'function') {
            CartManager.addToCart(productId, productName, productPrice, 1);
        } else if (typeof CartManager.addProduct === 'function') {
            CartManager.addProduct({
                id: productId,
                name: productName,
                price: productPrice,
                quantity: 1
            });
        } else {
            // Intentar agregar directamente al array si existe
            if (CartManager.items && Array.isArray(CartManager.items)) {
                const existingItem = CartManager.items.find(item => item.id === productId);
                if (existingItem) {
                    existingItem.quantity++;
                } else {
                    CartManager.items.push({
                        id: productId,
                        name: productName,
                        price: productPrice,
                        quantity: 1
                    });
                }
                if (typeof CartManager.updateDisplay === 'function') {
                    CartManager.updateDisplay();
                }
            }
        }
    }
    
    // Limpiar event listeners anteriores y agregar uno nuevo
    // Buscar tanto .product-card-clickable como .product-card con data-product-id
    const productos = document.querySelectorAll('.product-card-clickable, .product-card[data-product-id]');
    
    // Método 1: Event listener directo en cada producto
    productos.forEach((producto, index) => {
        // Clonar el elemento para remover todos los event listeners anteriores
        const nuevoProducto = producto.cloneNode(true);
        producto.parentNode.replaceChild(nuevoProducto, producto);
        
        // Agregar nuevo event listener
        nuevoProducto.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const datos = this.dataset;
            const productId = datos.productId;
            const productName = datos.productName;
            const productPrice = parseFloat(datos.productPrice);
            const productStock = parseFloat(datos.productStock || 0);
            const requiresWeight = datos.productRequiresWeight === 'true';
            const unit = datos.productUnit;
            
            // SIEMPRE usar el CartManager para manejar stock correctamente
            agregarAlCarrito(productId, productName, productPrice, productStock, requiresWeight, unit);
        });
        
        // Agregar indicador visual de que es clickeable
        nuevoProducto.style.cursor = 'pointer';
    });
    
    // Método 2: Event listener global como respaldo
    document.addEventListener('click', function(e) {
        if (e.target.closest('.product-card-clickable') && !e.defaultPrevented) {
            // Removed for security
            // El event listener directo debería manejar esto primero
        }
    }, true);
    
    // Atajos de teclado numéricos (1-9)
    document.addEventListener('keydown', function(e) {
        // Solo si no estamos en un input
        if (document.activeElement.tagName !== 'INPUT' && 
            document.activeElement.tagName !== 'TEXTAREA') {
            
            if (e.key >= '1' && e.key <= '9') {
                const index = parseInt(e.key) - 1;
                const productosVisibles = document.querySelectorAll('.product-card[data-product-id]:not([style*="display: none"]), .product-card-clickable:not([style*="display: none"])');
                
                if (productosVisibles[index]) {
                    productosVisibles[index].click();
                }
            }
        }
    });
    
    // Exponer función global para compatibilidad
    window.agregarAlCarrito = agregarAlCarrito;
    
    // FAILSAFE: Asegurar que EmergencySaleManager esté usando nuestras funciones mejoradas
    setTimeout(function() {
        if (typeof window.EmergencySaleManager !== 'undefined') {
            // Verificación final de EmergencySaleManager
            
            // Verificar si nuestras funciones mejoradas están presentes
            if (typeof window.EmergencySaleManager.showBulkEmergencyModal === 'function') {
                // EmergencySaleManager mejorado detectado
            } else {
                
                // Parche directo para emergencias
                const originalInitiate = window.EmergencySaleManager.initiate;
                window.EmergencySaleManager.initiate = function(productId, productName, productPrice, unit, requiresWeighing = false) {
                    this.currentProduct = {
                        id: productId,
                        name: productName,
                        price: productPrice || 0,
                        unit: unit || 'PZA',
                        requiresWeighing: requiresWeighing,
                        emergencySale: true
                    };
                    
                    if (requiresWeighing) {
                        this.showBulkEmergencyModal();
                    } else {
                        this.showNormalEmergencyModal();
                    }
                };
                
                // Agregar funciones mejoradas si no existen
                window.EmergencySaleManager.showBulkEmergencyModal = function() {
                    const product = this.currentProduct;
                    
                    Swal.fire({
                        icon: 'warning',
                        title: '⚠️ Producto a Granel Sin Stock',
                        html: `
                            <div class="text-start">
                                <p><strong>${product.name}</strong></p>
                                <p>Precio: $${(product.price || 0).toFixed(2)} por ${product.unit}</p>
                                <p class="text-danger">Stock registrado: 0 ${product.unit}</p>
                                <hr>
                                <div class="form-group">
                                    <label for="emergencyWeight" class="form-label">
                                        Cantidad a vender (${product.unit}):
                                    </label>
                                    <input type="number" 
                                           id="emergencyWeight" 
                                           class="form-control" 
                                           step="0.01" 
                                           min="0.01" 
                                           placeholder="Ejemplo: 1.5"
                                           autofocus>
                                    <small class="text-muted">
                                        Se agregará como venta de emergencia
                                    </small>
                                </div>
                            </div>
                        `,
                        showCancelButton: true,
                        confirmButtonText: '✅ Agregar al carrito',
                        cancelButtonText: '❌ Cancelar',
                        confirmButtonColor: '#28a745',
                        cancelButtonColor: '#dc3545',
                        focusConfirm: false,
                        backdrop: false,  // SIN backdrop para evitar el fondo gris
                        didOpen: () => {
                            const weightInput = document.getElementById('emergencyWeight');
                            if (weightInput) {
                                weightInput.focus();
                                weightInput.addEventListener('keydown', function(e) {
                                    if (e.key === 'Enter') {
                                        e.preventDefault();
                                        const confirmBtn = Swal.getConfirmButton();
                                        if (confirmBtn && !confirmBtn.disabled) {
                                            confirmBtn.click();
                                        }
                                    }
                                });
                            }
                        },
                        preConfirm: () => {
                            const weight = document.getElementById('emergencyWeight')?.value;
                            if (!weight || parseFloat(weight) <= 0) {
                                Swal.showValidationMessage('Por favor ingrese una cantidad válida');
                                return false;
                            }
                            return parseFloat(weight);
                        }
                    }).then((result) => {
                        if (result.isConfirmed && result.value) {
                            this.addEmergencyToCart(product.id, product.name, product.price, result.value, true);
                        }
                    });
                };
                
                window.EmergencySaleManager.showNormalEmergencyModal = function() {
                    const product = this.currentProduct;
                    
                    Swal.fire({
                        icon: 'warning',
                        title: '⚠️ Producto Sin Stock',
                        html: `
                            <div class="text-start">
                                <p><strong>${product.name}</strong></p>
                                <p>Precio: $${(product.price || 0).toFixed(2)}</p>
                                <p class="text-danger">Stock registrado: 0 unidades</p>
                                <hr>
                                <p class="text-info">
                                    <i class="bi bi-info-circle"></i> 
                                    Se agregará como venta de emergencia
                                </p>
                            </div>
                        `,
                        showCancelButton: true,
                        confirmButtonText: '✅ Agregar al carrito',
                        cancelButtonText: '❌ Cancelar',
                        confirmButtonColor: '#28a745',
                        cancelButtonColor: '#dc3545',
                        focusConfirm: true,
                        allowOutsideClick: false,
                        allowEnterKey: true,
                        backdrop: false  // SIN backdrop para evitar el fondo gris
                    }).then((result) => {
                        if (result.isConfirmed) {
                            this.addEmergencyToCart(product.id, product.name, product.price, 1);
                        }
                    });
                };
                
                window.EmergencySaleManager.addEmergencyToCart = function(productId, productName, productPrice, quantity, isBulk = false) {
                    const existingItem = CartManager.items.find(item => item.id === productId);
                    
                    if (existingItem) {
                        existingItem.quantity += quantity;
                        if (isBulk && existingItem.subtotal) {
                            existingItem.subtotal = existingItem.quantity * existingItem.price;
                        }
                    } else {
                        const newItem = {
                            id: productId,
                            name: productName,
                            price: productPrice,
                            quantity: quantity,
                            emergencySale: true,
                            stock: -1,
                            requiresWeighing: isBulk
                        };
                        
                        if (isBulk) {
                            newItem.subtotal = quantity * productPrice;
                            newItem.unit = this.currentProduct.unit;
                        }
                        
                        CartManager.items.push(newItem);
                    }
                    
                    CartManager.updateDisplay();
                    
                    const message = isBulk 
                        ? `${quantity} ${this.currentProduct.unit} de ${productName} (Emergencia)`
                        : `${productName} agregado (Venta de emergencia)`;
                        
                    if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
                        UIManager.showNotification(message, 'warning');
                    } else {
                        Swal.fire({
                            position: 'top-end',
                            icon: 'success',
                            title: message,
                            showConfirmButton: false,
                            timer: 1500,
                            toast: true,
                            backdrop: false  // SIN backdrop para evitar el fondo gris
                        });
                    }
                };
            }
        }
    }, 200);

    // Corrección crítica aplicada
});