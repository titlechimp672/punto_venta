/**
 * emergency.js - Sistema de Ventas de Emergencia
 * Permite vender productos sin stock registrado con alertas de seguimiento
 */

const EmergencySaleManager = {
    currentProduct: null,
    
    /**
     * Inicializar venta de emergencia para producto sin stock
     * @param {number} productId - ID del producto
     * @param {string} productName - Nombre del producto
     * @param {number} productPrice - Precio registrado
     * @param {string} unit - Unidad de medida
     * @param {boolean} requiresWeighing - Si requiere pesaje
     */
    initiate: function(productId, productName, productPrice, unit, requiresWeighing = false) {
        this.currentProduct = {
            id: productId,
            name: productName,
            price: productPrice,
            unit: unit,
            requiresWeighing: requiresWeighing,
            emergencySale: true
        };
        
        // Mostrar modal de confirmación
        this.showConfirmationModal();
    },
    
    /**
     * Mostrar modal de confirmación de venta de emergencia
     */
    showConfirmationModal: function() {
        if (typeof Swal !== 'undefined') {
            // Cerrar cualquier Swal que esté abierto para evitar conflictos
            Swal.close();
            Swal.fire({
                icon: 'warning',
                title: '⚠️ PRODUCTO SIN STOCK REGISTRADO',
                html: `
                    <div class="text-start mt-3">
                        <p><strong>📦 Producto:</strong> ${this.currentProduct.name}</p>
                        <p><strong>💰 Precio:</strong> $${this.currentProduct.price.toFixed(2)}</p>
                        <p><strong>📊 Stock registrado:</strong> <span class="text-danger">0 unidades</span></p>
                        <hr>
                        <div class="alert alert-info">
                            <i class="bi bi-lightbulb me-1"></i>
                            <strong>¿Tienes este producto físicamente disponible?</strong>
                            <br><small class="text-muted">
                                Se agregará 1 unidad al carrito con el precio actual.
                                <br><em>Nota: Es posible que ganes o pierdas en esta venta dado que no había stock registrado.</em>
                            </small>
                        </div>
                    </div>
                `,
                showCancelButton: true,
                confirmButtonText: '✅ Vender de todos modos',
                cancelButtonText: '🚫 Cancelar',
                confirmButtonColor: '#28a745',
                cancelButtonColor: '#6c757d',
                backdrop: false,  // SIN backdrop para evitar el fondo gris
                customClass: {
                    popup: 'emergency-sale-modal'
                }
            }).then((result) => {
                if (result.isConfirmed) {
                    this.processQuickEmergencySale();
                }
            });
        } else {
            // Fallback sin SweetAlert
            const proceed = confirm(
                `PRODUCTO SIN STOCK REGISTRADO\n\n` +
                `Producto: ${this.currentProduct.name}\n` +
                `Precio: $${this.currentProduct.price.toFixed(2)}\n` +
                `Stock registrado: 0 unidades\n\n` +
                `¿Vender de todos modos con precio actual?\n` +
                `(Se agregará 1 unidad al carrito)\n\n` +
                `Nota: Es posible que ganes o pierdas en esta venta.`
            );
            
            if (proceed) {
                this.processQuickEmergencySale();
            }
        }
    },
    
    /**
     * Mostrar modal de venta de emergencia
     */
    showSaleModal: function() {
        // Llenar datos en el modal
        this.populateEmergencyModal();
        
        // Mostrar modal SIN backdrop
        const modal = new bootstrap.Modal(document.getElementById('emergencySaleModal'), {
            backdrop: false,  // 🚫 Sin backdrop para evitar fondo gris
            keyboard: true    // Permitir cerrar con Escape
        });
        
        // Enfocar campo de precio cuando se abra el modal
        const modalElement = document.getElementById('emergencySaleModal');
        modalElement.addEventListener('shown.bs.modal', function() {
            const priceInput = document.getElementById('emergencyPrice');
            if (priceInput) {
                priceInput.focus();
                priceInput.select();
            }
        }, { once: true });
        
        modal.show();
    },
    
    /**
     * Llenar datos en el modal de venta de emergencia
     */
    populateEmergencyModal: function() {
        const elements = {
            productName: document.getElementById('emergencyProductName'),
            registeredPrice: document.getElementById('emergencyRegisteredPrice'),
            priceInput: document.getElementById('emergencyPrice'),
            quantityInput: document.getElementById('emergencyQuantity'),
            unitLabel: document.getElementById('emergencyUnit'),
            weightContainer: document.getElementById('emergencyWeightContainer'),
            quantityContainer: document.getElementById('emergencyQuantityContainer')
        };
        
        if (elements.productName) elements.productName.textContent = this.currentProduct.name;
        if (elements.registeredPrice) elements.registeredPrice.textContent = `$${this.currentProduct.price.toFixed(2)}`;
        if (elements.priceInput) elements.priceInput.value = this.currentProduct.price.toFixed(2);
        if (elements.unitLabel) elements.unitLabel.textContent = this.currentProduct.unit;
        
        // Manejar productos a granel vs productos por unidad
        if (this.currentProduct.requiresWeighing) {
            if (elements.quantityContainer) elements.quantityContainer.style.display = 'none';
            if (elements.weightContainer) elements.weightContainer.style.display = 'block';
            if (elements.quantityInput) elements.quantityInput.value = '1.00'; // Peso por defecto
        } else {
            if (elements.weightContainer) elements.weightContainer.style.display = 'none';
            if (elements.quantityContainer) elements.quantityContainer.style.display = 'block';
            if (elements.quantityInput) elements.quantityInput.value = '1'; // Cantidad por defecto
        }
        
        // Actualizar preview inicial
        this.updatePreview();
    },
    
    /**
     * Actualizar preview de cálculo
     */
    updatePreview: function() {
        const priceInput = document.getElementById('emergencyPrice');
        const quantityInput = document.getElementById('emergencyQuantity');
        const totalElement = document.getElementById('emergencyTotal');
        
        if (priceInput && quantityInput && totalElement) {
            const price = parseFloat(priceInput.value) || 0;
            const quantity = parseFloat(quantityInput.value) || 0;
            const total = price * quantity;
            
            totalElement.textContent = `$${total.toFixed(2)}`;
            
            // Actualizar preview detallado
            const unitPriceElement = document.getElementById('emergencyUnitPrice');
            const quantityDisplayElement = document.getElementById('emergencyQuantityDisplay');
            
            if (unitPriceElement) unitPriceElement.textContent = `$${price.toFixed(2)}`;
            if (quantityDisplayElement) {
                const unit = this.currentProduct?.unit || 'pz';
                quantityDisplayElement.textContent = `${quantity} ${unit}`;
            }
            
            // Habilitar/deshabilitar botón de agregar
            const addButton = document.getElementById('addEmergencyProduct');
            if (addButton) {
                addButton.disabled = price <= 0 || quantity <= 0;
            }
        }
    },
    
    /**
     * Procesar venta de emergencia
     */
    processEmergencySale: function() {
        const priceInput = document.getElementById('emergencyPrice');
        const quantityInput = document.getElementById('emergencyQuantity');
        const notesInput = document.getElementById('emergencyNotes');
        
        const price = parseFloat(priceInput.value);
        const quantity = parseFloat(quantityInput.value);
        const notes = notesInput ? notesInput.value.trim() : '';
        
        // Validaciones
        if (price <= 0) {
            UIManager.showError('El precio debe ser mayor a cero');
            return;
        }
        
        if (quantity <= 0) {
            UIManager.showError('La cantidad debe ser mayor a cero');
            return;
        }
        
        // Crear item de emergencia para el carrito
        const emergencyItem = {
            id: this.currentProduct.id,
            name: this.currentProduct.name,
            price: price,
            quantity: quantity,
            stock: -1, // Indicador de venta de emergencia
            unit: this.currentProduct.unit,
            requiresWeighing: this.currentProduct.requiresWeighing,
            emergencySale: true,
            originalPrice: this.currentProduct.price,
            notes: notes
        };
        
        // Agregar al carrito directamente
        CartManager.items.push(emergencyItem);
        CartManager.updateDisplay();
        
        // Cerrar modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('emergencySaleModal'));
        if (modal) modal.hide();
        
        // Mostrar confirmación
        this.showEmergencyAlert(emergencyItem);
        
        // Limpiar datos actuales
        this.currentProduct = null;
    },
    
    /**
     * Procesar venta de emergencia rápida (sin modal secundario)
     */
    processQuickEmergencySale: function() {
        if (!this.currentProduct) {
            // Removed for security
            return;
        }
        
        // Diferentes flujos según el tipo de producto
        if (this.currentProduct.requiresWeighing) {
            // PRODUCTOS A GRANEL: Abrir modal de peso directamente
            // Marcar que es una venta de emergencia para el BulkProductManager
            BulkProductManager.emergencyMode = true;
            BulkProductManager.open(
                this.currentProduct.id,
                this.currentProduct.name,
                this.currentProduct.price,
                this.currentProduct.unit,
                9999 // Stock alto para permitir cualquier cantidad
            );
        } else {
            // PRODUCTOS POR PIEZA: Verificar si ya existe y sumar o crear nuevo
            const existingItem = CartManager.items.find(item => item.id === this.currentProduct.id);
            
            if (existingItem) {
                // Si ya existe, incrementar cantidad
                existingItem.quantity += 1;
                
                // Asegurar que mantenga las propiedades de emergencia
                if (!existingItem.emergencySale) {
                    existingItem.emergencySale = true;
                    existingItem.stock = -1;
                    existingItem.originalPrice = existingItem.originalPrice || existingItem.price;
                    existingItem.notes = existingItem.notes || 'Venta de emergencia - sin stock registrado';
                }
            } else {
                // Si no existe, crear nuevo item
                const emergencyItem = {
                    id: this.currentProduct.id,
                    name: this.currentProduct.name,
                    price: this.currentProduct.price,
                    quantity: 1,
                    stock: -1, // Indicador de venta de emergencia
                    unit: this.currentProduct.unit,
                    requiresWeighing: false,
                    emergencySale: true,
                    originalPrice: this.currentProduct.price,
                    notes: 'Venta de emergencia - sin stock registrado'
                };
                
                CartManager.items.push(emergencyItem);
            }
            
            CartManager.updateDisplay();
            
            // Mostrar confirmación rápida con la cantidad correcta
            const finalItem = CartManager.items.find(item => item.id === this.currentProduct.id);
            this.showEmergencyAlert(finalItem);
        }
        
        // Limpiar datos actuales para permitir nuevos usos
        this.currentProduct = null;
    },
    
    /**
     * Mostrar notificación simple de venta de emergencia
     * @param {object} item - Item de emergencia vendido
     */
    showEmergencyAlert: function(item) {
        const message = `${item.name} agregado (${item.quantity} ${item.unit}) - Sin stock registrado`;
        UIManager.showNotification(message, 'warning');
    },
    
    /**
     * Resetear modal de venta de emergencia
     */
    resetModal: function() {
        const elements = {
            priceInput: document.getElementById('emergencyPrice'),
            quantityInput: document.getElementById('emergencyQuantity'),
            notesInput: document.getElementById('emergencyNotes'),
            totalElement: document.getElementById('emergencyTotal')
        };
        
        if (elements.priceInput) elements.priceInput.value = '';
        if (elements.quantityInput) elements.quantityInput.value = '';
        if (elements.notesInput) elements.notesInput.value = '';
        if (elements.totalElement) elements.totalElement.textContent = '$0.00';
    }
};

// Exportar para uso global
window.EmergencySaleManager = EmergencySaleManager;