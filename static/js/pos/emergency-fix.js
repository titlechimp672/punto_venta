/**
 * emergency-fix.js - Override completo del EmergencySaleManager
 * Debe cargarse DESPUÉS de emergency.js pero ANTES de que se use
 */

// Esperar a que todo esté completamente cargado
setTimeout(function() {
    // Aplicando fix definitivo de EmergencySaleManager

    // Verificar si el EmergencySaleManager original existe
    if (typeof window.EmergencySaleManager !== 'undefined') {
        // EmergencySaleManager original encontrado
    } else {
        // No se encontró EmergencySaleManager original
    }

    // Reemplazar completamente el EmergencySaleManager
    
    // Reemplazar completamente el EmergencySaleManager
    window.EmergencySaleManager = {
    currentProduct: null,
    
    /**
     * Inicializar venta de emergencia mejorada
     */
    initiate: function(productId, productName, productPrice, unit, requiresWeighing = false) {
        // Cerrar cualquier modal previo inmediatamente
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
        
        this.currentProduct = {
            id: productId,
            name: productName,
            price: productPrice || 0,
            unit: unit || 'PZA',
            requiresWeighing: requiresWeighing,
            emergencySale: true
        };
        
        // Usar setTimeout para asegurar que el modal anterior se cierre completamente
        setTimeout(() => {
            if (requiresWeighing) {
                this.showBulkEmergencyModal();
            } else {
                this.showNormalEmergencyModal();
            }
        }, 100);
    },
    
    /**
     * Modal para productos normales sin stock
     */
    showNormalEmergencyModal: function() {
        const product = this.currentProduct;
        
        // Cerrar cualquier modal previo
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
        
        setTimeout(() => {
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
                backdrop: false,  // SIN backdrop para evitar el fondo gris
                didOpen: () => {
                    // Asegurar que el botón confirmar esté habilitado y con focus
                    const confirmBtn = Swal.getConfirmButton();
                    if (confirmBtn) {
                        confirmBtn.disabled = false;
                        confirmBtn.focus();
                    }
                    
                    // Listener para Enter
                    document.addEventListener('keydown', function enterHandler(e) {
                        if (e.key === 'Enter' && !e.defaultPrevented) {
                            e.preventDefault();
                            const confirmBtn = Swal.getConfirmButton();
                            if (confirmBtn && !confirmBtn.disabled) {
                                confirmBtn.click();
                            }
                            document.removeEventListener('keydown', enterHandler);
                        }
                    });
                }
            }).then((result) => {
                if (result.isConfirmed) {
                    this.addEmergencyToCart(product.id, product.name, product.price, 1);
                }
            });
        }, 100);
    },
    
    /**
     * Modal para productos a granel sin stock
     */
    showBulkEmergencyModal: function() {
        const product = this.currentProduct;
        
        // Cerrar cualquier modal previo
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
        
        setTimeout(() => {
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
                    // Focus en el input
                    const weightInput = document.getElementById('emergencyWeight');
                    if (weightInput) {
                        weightInput.focus();
                        
                        // Enter en el input confirma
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
                    this.addEmergencyToCart(
                        product.id, 
                        product.name, 
                        product.price, 
                        result.value,
                        true // es a granel
                    );
                }
            });
        }, 100);
    },
    
    /**
     * Agregar producto de emergencia al carrito
     */
    addEmergencyToCart: function(productId, productName, productPrice, quantity, isBulk = false) {
        // Buscar si ya existe
        const existingItem = CartManager.items.find(item => item.id === productId);
        
        if (existingItem) {
            // Si ya existe, solo incrementar cantidad
            existingItem.quantity += quantity;
            if (isBulk && existingItem.subtotal) {
                existingItem.subtotal = existingItem.quantity * existingItem.price;
            }
        } else {
            // Agregar nuevo item
            const newItem = {
                id: productId,
                name: productName,
                price: productPrice,
                quantity: quantity,
                emergencySale: true,
                stock: -1, // Indicador de sin stock
                requiresWeighing: isBulk
            };
            
            if (isBulk) {
                newItem.subtotal = quantity * productPrice;
                newItem.unit = this.currentProduct.unit;
            }
            
            CartManager.items.push(newItem);
        }
        
        // Actualizar display
        CartManager.updateDisplay();
        
        // Notificación de éxito
        const message = isBulk 
            ? `${quantity} ${this.currentProduct.unit} de ${productName} (Emergencia)`
            : `${productName} agregado (Venta de emergencia)`;
            
        // Usar UIManager si está disponible, sino console.log
        if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
            UIManager.showNotification(message, 'warning');
        } else {
            // Notificación simple con SweetAlert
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
    },
    
    /**
     * Procesar venta de emergencia (compatibilidad)
     */
    processEmergencySale: function() {
        if (this.currentProduct) {
            if (this.currentProduct.requiresWeighing) {
                this.showBulkEmergencyModal();
            } else {
                this.showNormalEmergencyModal();
            }
        }
    },
    
    /**
     * Otros métodos para compatibilidad - BLOQUEADO
     */
    showConfirmationModal: function() {
        // Log removed for security
        // Stack trace removed for security
        
        // Redirigir a la versión correcta según el tipo de producto
        if (this.currentProduct && this.currentProduct.requiresWeighing) {
            // Log removed for security
            this.showBulkEmergencyModal();
        } else {
            // Log removed for security 
            this.showNormalEmergencyModal();
        }
    },
    
    showDetailsModal: function() {
        // Implementar si es necesario
    },
    
    calculateEmergencyTotal: function() {
        // Implementar si es necesario
    },
    
    updateEmergencyPreview: function() {
        // Implementar si es necesario
    }
};

    // Log removed for security

    // Verificar que el reemplazo funcionó
    if (typeof window.EmergencySaleManager !== 'undefined') {
        // Log removed for security
        // Log removed for security
    } else {
        // Error silenced for security
    }
}, 10); // Esperar solo 10ms para que ocurra antes que otros scripts

// SEGUNDO OVERRIDE más agresivo después de más tiempo
setTimeout(function() {
    // Log removed for security
    
    // Forzar el reemplazo de métodos específicos que podrían estar siendo llamados
    if (window.EmergencySaleManager) {
        // Sobrescribir initiate de manera más directa
        window.EmergencySaleManager.initiate = function(productId, productName, productPrice, unit, requiresWeighing = false) {
            // Log removed for security
            // Log removed for security
            
            // Cerrar cualquier modal previo
            if (typeof Swal !== 'undefined') {
                Swal.close();
            }
            
            this.currentProduct = {
                id: productId,
                name: productName,
                price: productPrice || 0,
                unit: unit || 'PZA',
                requiresWeighing: requiresWeighing,
                emergencySale: true
            };
            
            // Esperar un poco y mostrar el modal correcto
            setTimeout(() => {
                if (requiresWeighing) {
                    // Log removed for security
                    this.showBulkEmergencyModal();
                } else {
                    // Log removed for security
                    this.showNormalEmergencyModal();
                }
            }, 150);
        };
        
        // Sobrescribir showConfirmationModal para bloquearlo completamente
        window.EmergencySaleManager.showConfirmationModal = function() {
            // Log removed for security
            
            if (this.currentProduct && this.currentProduct.requiresWeighing) {
                // Log removed for security
                this.showBulkEmergencyModal();
            } else {
                // Log removed for security
                this.showNormalEmergencyModal();
            }
        };
        
        // Log removed for security
    }
}, 100); // Override más tardío para asegurar que funcione