/**
 * cart.js - Gestión del carrito de compras
 * Sistema POS - Punto de Venta
 */

// Namespace para el carrito
const CartManager = {
    // Estado del carrito
    items: [],
    total: 0,
    
    /**
     * Agregar producto al carrito
     * @param {number} productId - ID del producto
     * @param {string} productName - Nombre del producto
     * @param {number} productPrice - Precio del producto
     * @param {number} stock - Stock disponible
     * @param {boolean} requiresWeighing - Si requiere pesaje
     * @param {string} unit - Unidad de medida
     */
    add: function(productId, productName, productPrice, stock, requiresWeighing, unit) {
        // Validar stock PRIMERO, antes de cualquier otra lógica
        if (stock <= 0) {
            // Removed for security
            // Removed for security
            
            // 🆕 Usar función MEJORADA directa para ventas de emergencia
            CartManager.handleEmergencySale(productId, productName, productPrice, unit, requiresWeighing);
            return;
        }
        
        // Si requiere pesaje, usar nuestro modal mejorado independientemente del stock
        if (requiresWeighing) {
            // Removed for security
            // Removed for security
            this.handleBulkProduct(productId, productName, productPrice, unit, stock);
            return;
        }
        
        // Buscar si el producto ya existe en el carrito
        const existingItem = this.items.find(item => item.id === productId);
        
        if (existingItem) {
            // Verificar stock antes de incrementar
            if (existingItem.quantity < stock) {
                existingItem.quantity += 1;
            } else {
                UIManager.showStockWarning(productName, stock);
                return;
            }
        } else {
            // Agregar nuevo producto
            this.items.push({
                id: productId,
                name: productName,
                price: productPrice,
                quantity: 1,
                stock: stock,
                unit: unit,
                requiresWeighing: requiresWeighing
            });
        }
        
        this.updateDisplay();
        
        // Mostrar notificación simple para productos normales
        const addedItem = this.items.find(item => item.id === productId);
        if (addedItem && !addedItem.emergencySale) {
            UIManager.showNotification(`${productName} agregado`, 'success');
        }
    },
    
    /**
     * Eliminar producto del carrito
     * @param {number} productId - ID del producto a eliminar
     */
    remove: function(productId) {
        // Convertir a número para comparación consistente
        const numericProductId = parseInt(productId);
        const originalLength = this.items.length;
        
        this.items = this.items.filter(item => parseInt(item.id) !== numericProductId);
        
        // Solo log si no se encontró el producto (error) - sin exponer ID
        if (originalLength === this.items.length) {
            // Removed for security
        }
        
        this.updateDisplay();
    },
    
    /**
     * Actualizar cantidad de un producto
     * @param {number} productId - ID del producto
     * @param {number} newQuantity - Nueva cantidad
     * @param {number} maxStock - Stock máximo disponible
     */
    updateQuantity: function(productId, newQuantity, maxStock = null) {
        // Convertir productId a número para comparación consistente
        const numericProductId = parseInt(productId);
        
        if (newQuantity <= 0) {
            this.remove(numericProductId);
            return;
        }
        
        const item = this.items.find(item => parseInt(item.id) === numericProductId);
        if (item) {
            const stockLimit = maxStock || item.stock || 99999;
            
            // Para productos de emergencia, permitir cualquier cantidad
            if (item.emergencySale && item.stock === -1) {
                item.quantity = newQuantity;
            } else if (newQuantity > stockLimit) {
                UIManager.showStockWarning(item.name, stockLimit);
                item.quantity = stockLimit;
            } else {
                item.quantity = newQuantity;
            }
            
            this.updateDisplay();
        } else {
            // No exponer IDs de productos por seguridad
            // Removed for security
        }
    },
    
    /**
     * Limpiar todo el carrito
     */
    clear: function() {
        this.items = [];
        this.total = 0;
        this.updateDisplay();
        // Limpiar también localStorage
        try {
            localStorage.removeItem('posCart');
        } catch (error) {
            // Error silenciado
        }
    },
    
    /**
     * Limpiar productos obsoletos del carrito
     */
    cleanObsoleteItems: function() {
        const originalLength = this.items.length;
        this.items = this.items.filter(item => {
            const productCard = document.querySelector(`[data-product-id="${item.id}"]`);
            return productCard !== null;
        });
        
        const removedCount = originalLength - this.items.length;
        if (removedCount > 0) {
            this.updateDisplay();
            if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
                UIManager.showNotification(
                    `Se eliminaron ${removedCount} productos obsoletos del carrito`, 
                    'warning'
                );
            }
        }
        return removedCount;
    },
    
    /**
     * Calcular totales del carrito
     * @returns {object} Objeto con subtotal, iva, descuento y total
     */
    calculateTotals: function() {
        const subtotal = this.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
        const descuento = 0; // TODO: Implementar lógica de descuentos
        const iva = (subtotal - descuento) * 0.16;
        const total = subtotal - descuento + iva;
        
        return {
            subtotal: subtotal,
            descuento: descuento,
            iva: iva,
            total: total
        };
    },
    
    /**
     * Actualizar la visualización del carrito
     */
    updateDisplay: function() {
        const cartItemsContainer = document.getElementById('cartItems');
        const payBtn = document.getElementById('payBtn');
        const itemCount = document.getElementById('itemCount');
        
        if (this.items.length === 0) {
            // Mostrar carrito vacío
            cartItemsContainer.innerHTML = `
                <div class="empty-cart">
                    <i class="bi bi-cart-x"></i>
                    <p class="mb-0">Carrito vacío</p>
                    <small>Agrega productos para comenzar</small>
                </div>
            `;
            payBtn.disabled = true;
            if (itemCount) itemCount.textContent = '0 artículos';
            document.getElementById('grandTotal').textContent = '$0.00';
            return;
        }
        
        // Renderizar items del carrito
        cartItemsContainer.innerHTML = this.renderCartItems();
        
        // Calcular y mostrar totales
        const totals = this.calculateTotals();
        this.updateTotalsDisplay(totals);
        
        // Actualizar contador y botón de pago
        const totalArticles = this.items.length;
        if (itemCount) {
            itemCount.textContent = `${totalArticles} artículo${totalArticles !== 1 ? 's' : ''}`;
        }
        
        payBtn.disabled = false;
        this.total = totals.total;
    },
    
    /**
     * Renderizar HTML de los items del carrito
     * @returns {string} HTML de los items
     */
    renderCartItems: function() {
        return this.items.map(item => {
            const isPiece = this.isUnitPiece(item.unit);
            const minQuantity = isPiece ? 1 : 0.1;
            const isAtMinimum = item.quantity <= minQuantity;
            const isAtMaximum = item.stock && item.quantity >= item.stock;
            const displayQuantity = isPiece ? item.quantity.toString() : item.quantity.toFixed(2);
            
            return `
            <div class="cart-item">
                <div class="cart-item-info">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">$${item.price.toFixed(2)} c/u</div>
                    ${item.stock ? `<small class="text-muted">Stock: ${item.stock}</small>` : ''}
                </div>
                <div class="cart-item-controls">
                    <div class="qty-group">
                        <button class="qty-btn-left ${isAtMinimum ? 'disabled' : ''}" 
                                onclick="CartManager.updateQuantity(${item.id}, ${item.quantity - (isPiece ? 1 : 0.1)})" 
                                ${isAtMinimum ? 'disabled' : ''}>
                            <i class="bi bi-dash"></i>
                        </button>
                        <input type="number" class="qty-input-center ${isPiece ? 'centered' : ''}" 
                               value="${displayQuantity}" 
                               onchange="CartManager.updateQuantity(${item.id}, parseFloat(this.value), ${item.stock || 99999})" 
                               min="${minQuantity}" 
                               max="${item.stock || 99999}"
                               step="${isPiece ? '1' : '0.1'}">
                        <button class="qty-btn-right ${isAtMaximum ? 'disabled' : ''}" 
                                onclick="CartManager.updateQuantity(${item.id}, ${item.quantity + (isPiece ? 1 : 0.1)}, ${item.stock || 99999})" 
                                ${isAtMaximum ? 'disabled' : ''}>
                            <i class="bi bi-plus"></i>
                        </button>
                    </div>
                    <div class="item-subtotal">$${(item.price * item.quantity).toFixed(2)}</div>
                    <button class="qty-btn-delete" onclick="CartManager.remove(${item.id})">
                        <i class="bi bi-x"></i>
                    </button>
                </div>
            </div>
            `;
        }).join('');
    },
    
    /**
     * Actualizar la visualización de totales
     * @param {object} totals - Objeto con los totales calculados
     */
    updateTotalsDisplay: function(totals) {
        const elements = {
            subtotal: document.getElementById('subtotal'),
            discount: document.getElementById('discount'),
            tax: document.getElementById('tax'),
            grandTotal: document.getElementById('grandTotal')
        };
        
        if (elements.subtotal) elements.subtotal.textContent = `$${totals.subtotal.toFixed(2)}`;
        if (elements.discount) elements.discount.textContent = `$${totals.descuento.toFixed(2)}`;
        if (elements.tax) elements.tax.textContent = `$${totals.iva.toFixed(2)}`;
        if (elements.grandTotal) elements.grandTotal.textContent = `$${totals.total.toFixed(2)}`;
    },
    
    /**
     * Verificar si la unidad es por pieza
     * @param {string} unit - Unidad de medida
     * @returns {boolean} True si es por pieza
     */
    isUnitPiece: function(unit) {
        const pieceUnits = ['Pieza', 'Lata', 'Botella', 'Paquete', 'pz'];
        return pieceUnits.includes(unit);
    },
    
    /**
     * Obtener datos del carrito para procesar venta
     * @returns {array} Array de items para enviar al servidor
     */
    getCartData: function() {
        return this.items.map(item => ({
            id: item.id,
            cantidad: item.quantity,
            precio: item.price
        }));
    },
    
    /**
     * Manejar producto a granel CON stock
     * @param {string} productId - ID del producto
     * @param {string} productName - Nombre del producto  
     * @param {number} productPrice - Precio del producto
     * @param {string} unit - Unidad de medida
     * @param {number} stock - Stock disponible
     */
    handleBulkProduct: function(productId, productName, productPrice, unit, stock) {
        // Removed for security
        // Removed for security
        
        // Cerrar cualquier modal previo
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
        
        // Esperar un momento para que el modal anterior se cierre
        setTimeout(() => {
            // Removed for security
            this.showBulkProductModal(productId, productName, productPrice, unit, stock);
        }, 100);
    },

    /**
     * Manejar venta de emergencia con modal mejorado
     * @param {string} productId - ID del producto
     * @param {string} productName - Nombre del producto  
     * @param {number} productPrice - Precio del producto
     * @param {string} unit - Unidad de medida
     * @param {boolean} requiresWeighing - Si requiere pesaje
     */
    handleEmergencySale: function(productId, productName, productPrice, unit, requiresWeighing) {
        // Removed for security
        // Removed for security
        
        // Cerrar cualquier modal previo
        if (typeof Swal !== 'undefined') {
            Swal.close();
        }
        
        // Esperar un momento para que el modal anterior se cierre
        setTimeout(() => {
            if (requiresWeighing) {
                // Removed for security
                this.showBulkEmergencyModal(productId, productName, productPrice, unit);
            } else {
                // Removed for security
                this.showNormalEmergencyModal(productId, productName, productPrice, unit);
            }
        }, 100);
    },
    
    /**
     * Modal para productos a granel CON stock
     */
    showBulkProductModal: function(productId, productName, productPrice, unit, stock) {
        // Removed for security
        
        // Verificar cuánto ya tenemos en el carrito
        const existingItem = this.items.find(item => item.id === productId);
        const alreadyInCart = existingItem ? existingItem.quantity : 0;
        const availableStock = Math.max(0, stock - alreadyInCart);
        
        // Removed for security
        
        if (availableStock <= 0) {
            // Removed for security
            Swal.fire({
                icon: 'warning',
                title: 'Stock Insuficiente',
                text: `Ya tienes ${alreadyInCart} ${unit} de ${productName} en el carrito. Stock total: ${stock} ${unit}`,
                confirmButtonText: 'Entendido',
                backdrop: false  // SIN backdrop para evitar el fondo gris
            });
            return;
        }
        
        Swal.fire({
            icon: 'info',
            title: `📦 ${productName}`,
            html: `
                <div class="text-start">
                    <p><strong>Precio:</strong> $${productPrice.toFixed(2)} por ${unit}</p>
                    <p><strong>Stock disponible:</strong> ${availableStock} ${unit}</p>
                    ${alreadyInCart > 0 ? `<p class="text-info"><small>Ya tienes ${alreadyInCart} ${unit} en el carrito</small></p>` : ''}
                    <hr>
                    <div class="form-group">
                        <label for="bulkWeight" class="form-label">
                            Cantidad a comprar (${unit}):
                        </label>
                        <input type="number" 
                               id="bulkWeight" 
                               class="form-control" 
                               step="0.01" 
                               min="0.01" 
                               max="${availableStock}"
                               placeholder="Ejemplo: 1.5"
                               autofocus>
                        <small class="text-muted">
                            Máximo disponible: ${availableStock} ${unit}
                        </small>
                    </div>
                </div>
            `,
            showCancelButton: true,
            confirmButtonText: '✅ Agregar al carrito',
            cancelButtonText: '❌ Cancelar',
            confirmButtonColor: '#198754',
            cancelButtonColor: '#6c757d',
            focusConfirm: false,
            backdrop: false,  // SIN backdrop
            didOpen: () => {
                // Usar setTimeout para asegurar que el modal esté completamente renderizado
                setTimeout(() => {
                    const weightInput = document.getElementById('bulkWeight');
                    if (weightInput) {
                        weightInput.focus();
                        weightInput.select(); // Seleccionar cualquier texto que pueda haber
                        // Removed for security
                        
                        // Enter en el input confirma
                        weightInput.addEventListener('keydown', function(e) {
                            if (e.key === 'Enter') {
                                e.preventDefault();
                                const confirmBtn = Swal.getConfirmButton();
                                if (confirmBtn && !confirmBtn.disabled) {
                                    // Removed for security
                                    confirmBtn.click();
                                }
                            }
                        });
                        
                        // Validación en tiempo real
                        weightInput.addEventListener('input', function() {
                            const value = parseFloat(this.value) || 0;
                            const confirmBtn = Swal.getConfirmButton();
                            if (confirmBtn) {
                                confirmBtn.disabled = value <= 0 || value > availableStock;
                                // Removed for security
                            }
                        });
                    }
                    
                    // Asegurar que el botón esté habilitado inicialmente
                    const confirmBtn = Swal.getConfirmButton();
                    if (confirmBtn) {
                        confirmBtn.disabled = false;
                        // Removed for security
                    }
                }, 100); // 100ms de retraso para asegurar renderizado completo
            },
            preConfirm: () => {
                const weight = document.getElementById('bulkWeight')?.value;
                const weightNum = parseFloat(weight);
                
                if (!weight || weightNum <= 0) {
                    Swal.showValidationMessage('Por favor ingrese una cantidad válida');
                    return false;
                }
                
                if (weightNum > availableStock) {
                    Swal.showValidationMessage(`Cantidad máxima disponible: ${availableStock} ${unit}`);
                    return false;
                }
                
                return weightNum;
            }
        }).then((result) => {
            if (result.isConfirmed && result.value) {
                // Removed for security
                this.addBulkToCart(productId, productName, productPrice, result.value, unit, stock);
            } else {
                // Removed for security
            }
        });
    },

    /**
     * Modal para productos normales sin stock
     */
    showNormalEmergencyModal: function(productId, productName, productPrice, unit) {
        // Removed for security
        
        Swal.fire({
            icon: 'warning',
            title: '⚠️ Producto Sin Stock',
            html: `
                <div class="text-start">
                    <p><strong>${productName}</strong></p>
                    <p>Precio: $${(productPrice || 0).toFixed(2)}</p>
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
                // Asegurar que el botón esté habilitado y con focus
                const confirmBtn = Swal.getConfirmButton();
                if (confirmBtn) {
                    confirmBtn.disabled = false;
                    confirmBtn.focus();
                    // Removed for security
                }
                
                // Agregar evento Enter con alta prioridad
                const popup = Swal.getPopup();
                if (popup) {
                    const handleEnter = (e) => {
                        if (e.key === 'Enter' && !e.shiftKey) {
                            e.preventDefault();
                            e.stopPropagation();  // Evitar que otros handlers interfieran
                            const confirmBtn = Swal.getConfirmButton();
                            if (confirmBtn && !confirmBtn.disabled) {
                                // Removed for security
                                confirmBtn.click();
                                return false;
                            }
                        }
                    };
                    popup.addEventListener('keydown', handleEnter, { capture: true }); // Capturar antes que otros
                    
                    // También agregar evento global mientras el modal esté abierto
                    const globalEnter = (e) => {
                        if (e.key === 'Enter' && Swal.isVisible()) {
                            e.preventDefault();
                            e.stopPropagation();
                            const confirmBtn = Swal.getConfirmButton();
                            if (confirmBtn && !confirmBtn.disabled) {
                                // Removed for security
                                confirmBtn.click();
                            }
                        }
                    };
                    document.addEventListener('keydown', globalEnter, { capture: true });
                    
                    // Limpiar el event listener global cuando el modal se cierre
                    popup.addEventListener('hidden.bs.modal', () => {
                        document.removeEventListener('keydown', globalEnter, { capture: true });
                    });
                    
                    // Removed for security
                }
            }
        }).then((result) => {
            if (result.isConfirmed) {
                // Removed for security
                this.addEmergencyToCart(productId, productName, productPrice, 1, false, unit);
            } else {
                // Removed for security
            }
        });
    },
    
    /**
     * Modal para productos a granel sin stock
     */
    showBulkEmergencyModal: function(productId, productName, productPrice, unit) {
        // Removed for security
        
        Swal.fire({
            icon: 'warning',
            title: '⚠️ Producto a Granel Sin Stock',
            html: `
                <div class="text-start">
                    <p><strong>${productName}</strong></p>
                    <p>Precio: $${(productPrice || 0).toFixed(2)} por ${unit}</p>
                    <p class="text-danger">Stock registrado: 0 ${unit}</p>
                    <hr>
                    <div class="form-group">
                        <label for="emergencyWeight" class="form-label">
                            Cantidad a vender (${unit}):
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
                // Usar setTimeout para asegurar que el modal esté completamente renderizado
                setTimeout(() => {
                    const weightInput = document.getElementById('emergencyWeight');
                    if (weightInput) {
                        weightInput.focus();
                        weightInput.select(); // Seleccionar cualquier texto que pueda haber
                        // Removed for security
                        
                        // Enter en el input confirma
                        weightInput.addEventListener('keydown', function(e) {
                            if (e.key === 'Enter') {
                                e.preventDefault();
                                const confirmBtn = Swal.getConfirmButton();
                                if (confirmBtn && !confirmBtn.disabled) {
                                    // Removed for security
                                    confirmBtn.click();
                                }
                            }
                        });
                    }
                    
                    // Asegurar que el botón esté habilitado
                    const confirmBtn = Swal.getConfirmButton();
                    if (confirmBtn) {
                        confirmBtn.disabled = false;
                        // Removed for security
                    }
                }, 100); // 100ms de retraso para asegurar renderizado completo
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
                // Removed for security
                this.addEmergencyToCart(productId, productName, productPrice, result.value, true, unit);
            } else {
                // Removed for security
            }
        });
    },
    
    /**
     * Agregar producto a granel CON stock al carrito
     */
    addBulkToCart: function(productId, productName, productPrice, quantity, unit, stock) {
        // Removed for security
        
        // Buscar si ya existe
        const existingItem = this.items.find(item => item.id === productId);
        
        if (existingItem) {
            // Si ya existe, solo incrementar cantidad
            existingItem.quantity += quantity;
            // Removed for security
            existingItem.subtotal = existingItem.quantity * existingItem.price;
        } else {
            // Agregar nuevo item
            const newItem = {
                id: productId,
                name: productName,
                price: productPrice,
                quantity: quantity,
                stock: stock,
                requiresWeighing: true,
                unit: unit,
                subtotal: quantity * productPrice
            };
            
            this.items.push(newItem);
            // Removed for security
        }
        
        // Actualizar display
        this.updateDisplay();
        
        // Notificación de éxito
        const message = `${quantity} ${unit} de ${productName} agregado`;
            
        // Usar UIManager si está disponible, sino SweetAlert
        if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
            UIManager.showNotification(message, 'success');
        } else {
            // Removed for security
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
        
        // 🎯 FOCUS: También regresar foco al input de búsqueda después de productos normales
        setTimeout(() => {
            this.returnFocusToSearch();
        }, 200);
    },

    /**
     * Agregar producto de emergencia al carrito
     */
    addEmergencyToCart: function(productId, productName, productPrice, quantity, isBulk, unit) {
        // Removed for security
        
        // Buscar si ya existe
        const existingItem = this.items.find(item => item.id === productId);
        
        if (existingItem) {
            // Si ya existe, incrementar cantidad Y MARCAR COMO EMERGENCIA
            existingItem.quantity += quantity;
            existingItem.emergencySale = true;  // 🚨 CRÍTICO: Marcar como venta de emergencia
            existingItem.stock = -1;  // Indicador de sin stock
            // Removed for security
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
                requiresWeighing: isBulk,
                unit: unit
            };
            
            if (isBulk) {
                newItem.subtotal = quantity * productPrice;
            }
            
            this.items.push(newItem);
            // Removed for security
        }
        
        // Actualizar display
        this.updateDisplay();
        
        // Notificación de éxito
        const message = isBulk 
            ? `${quantity} ${unit} de ${productName} (Emergencia)`
            : `${productName} agregado (Venta de emergencia)`;
            
        // Usar UIManager si está disponible, sino SweetAlert
        if (typeof UIManager !== 'undefined' && UIManager.showNotification) {
            UIManager.showNotification(message, 'warning');
        } else {
            // Removed for security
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
        
        // 🎯 FOCUS: Regresar foco al input de búsqueda después de venta de emergencia
        setTimeout(() => {
            this.returnFocusToSearch();
        }, 200); // Esperar un momento para que se complete la notificación
    },
    
    /**
     * Regresar foco al input de búsqueda
     */
    returnFocusToSearch: function() {
        // 🚫 VERIFICAR SI HAY UN MODAL ABIERTO - No robar el foco si hay modal activo
        const isModalOpen = this.checkForOpenModals();
        if (isModalOpen) {
            return;
        }
        
        // Buscar el input de búsqueda con diferentes IDs posibles
        const searchSelectors = [
            '#searchInput',
            '#productSearch',
            '.search-input',
            'input[placeholder*="buscar"]',
            'input[placeholder*="Buscar"]'
        ];
        
        let searchInput = null;
        
        for (let selector of searchSelectors) {
            searchInput = document.querySelector(selector);
            if (searchInput) {
                break;
            }
        }
        
        if (searchInput) {
            try {
                // Asegurar que el input esté visible y habilitado
                if (searchInput.offsetParent !== null && !searchInput.disabled) {
                    searchInput.focus();
                    
                    // Si existe SearchManager, usar su método
                    if (typeof SearchManager !== 'undefined' && SearchManager.focusInput) {
                        setTimeout(() => {
                            SearchManager.focusInput();
                        }, 100);
                    }
                }
            } catch (error) {
                // Error silencioso para no exponer información del sistema
            }
        } else {
            // Fallback: intentar enfocar cualquier input visible tipo text
            const fallbackInput = document.querySelector('input[type="text"]:not([style*="display: none"]):not([disabled])');
            if (fallbackInput) {
                fallbackInput.focus();
            }
        }
    },
    
    /**
     * Verificar si hay modales abiertos
     * @returns {boolean} True si hay algún modal visible
     */
    checkForOpenModals: function() {
        // Verificar SweetAlert2
        if (typeof Swal !== 'undefined' && Swal.isVisible()) {
            return true;
        }
        
        // Verificar Bootstrap modals
        const bootstrapModals = document.querySelectorAll('.modal.show');
        if (bootstrapModals.length > 0) {
            return true;
        }
        
        // Verificar otros tipos de modal
        const genericModals = document.querySelectorAll('.modal[style*="display: block"], .swal2-container[style*="display: flex"]');
        if (genericModals.length > 0) {
            return true;
        }
        
        return false;
    }
};

// Exportar para uso global (si no se usa módulos ES6)
window.CartManager = CartManager;