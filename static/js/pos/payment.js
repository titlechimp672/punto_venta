/**
 * payment.js - Gestión de pagos y transacciones
 * Sistema POS - Punto de Venta
 */

const PaymentManager = {
    isProcessing: false,
    
    /**
     * Iniciar proceso de pago
     */
    process: function() {
        if (CartManager.items.length === 0) {
            UIManager.showWarning('El carrito está vacío');
            return;
        }
        
        // Calcular totales
        const totals = CartManager.calculateTotals();
        
        // Llenar información en el modal
        this.fillPaymentModal(totals);
        
        // Resetear formulario
        this.resetPaymentForm();
        
        // Mostrar modal SIN backdrop
        const modal = new bootstrap.Modal(document.getElementById('modalCobro'), {
            backdrop: false,  // 🚫 Sin backdrop para evitar fondo gris
            keyboard: true    // Permitir cerrar con Escape
        });
        
        // Enfocar input de dinero recibido cuando el modal esté listo
        const modalElement = document.getElementById('modalCobro');
        modalElement.addEventListener('shown.bs.modal', function() {
            setTimeout(() => {
                const dineroInput = document.getElementById('dineroRecibido');
                if (dineroInput) {
                    dineroInput.focus();
                    dineroInput.select();
                    // Removed for security
                    
                    // Agregar evento Enter para completar la venta
                    dineroInput.addEventListener('keydown', function(e) {
                        if (e.key === 'Enter') {
                            e.preventDefault();
                            const btnCompletar = document.getElementById('btnCompletarVenta');
                            if (btnCompletar && !btnCompletar.disabled) {
                                // Removed for security
                                PaymentManager.complete();
                            }
                        }
                    });
                }
            }, 100); // Pequeño retraso para asegurar renderizado completo
        }, { once: true });
        
        modal.show();
    },
    
    /**
     * Llenar información del modal de pago
     * @param {object} totals - Totales calculados
     */
    fillPaymentModal: function(totals) {
        const elements = {
            subtotal: document.getElementById('pagoSubtotal'),
            descuento: document.getElementById('pagoDescuento'),
            iva: document.getElementById('pagoIva'),
            total: document.getElementById('pagoTotal')
        };
        
        if (elements.subtotal) elements.subtotal.textContent = `$${totals.subtotal.toFixed(2)}`;
        if (elements.descuento) elements.descuento.textContent = `$${totals.descuento.toFixed(2)}`;
        if (elements.iva) elements.iva.textContent = `$${totals.iva.toFixed(2)}`;
        if (elements.total) elements.total.textContent = `$${totals.total.toFixed(2)}`;
    },
    
    /**
     * Resetear formulario de pago
     */
    resetPaymentForm: function() {
        const metodoPago = document.getElementById('metodoPago');
        const dineroRecibido = document.getElementById('dineroRecibido');
        const cambioDisplay = document.getElementById('cambioDisplay');
        
        if (metodoPago) metodoPago.value = 'efectivo';
        if (dineroRecibido) dineroRecibido.value = '';
        if (cambioDisplay) cambioDisplay.textContent = '$0.00';
        
        this.togglePaymentMethod();
    },
    
    /**
     * Establecer cantidad de dinero recibido
     * @param {number} cantidad - Cantidad recibida
     */
    setAmount: function(cantidad) {
        const dineroInput = document.getElementById('dineroRecibido');
        if (dineroInput) {
            dineroInput.value = cantidad;
            this.calculateChange();
            dineroInput.focus(); // Mantener foco para Enter
            dineroInput.select(); // Seleccionar todo el texto para fácil edición
            // Removed for security
        }
    },
    
    /**
     * Establecer cantidad exacta
     */
    setExactAmount: function() {
        const total = this.getCurrentTotal();
        this.setAmount(total);
    },
    
    /**
     * Calcular cambio
     */
    calculateChange: function() {
        const total = this.getCurrentTotal();
        const recibido = parseFloat(document.getElementById('dineroRecibido').value) || 0;
        const cambio = Math.max(0, recibido - total);
        
        const cambioDisplay = document.getElementById('cambioDisplay');
        if (cambioDisplay) {
            cambioDisplay.textContent = `$${cambio.toFixed(2)}`;
        }
        
        // Habilitar/deshabilitar botón de completar
        const btnCompletar = document.getElementById('btnCompletarVenta');
        if (btnCompletar) {
            btnCompletar.disabled = recibido < total;
        }
    },
    
    /**
     * Obtener total actual de la venta
     * @returns {number} Total de la venta
     */
    getCurrentTotal: function() {
        const totalElement = document.getElementById('pagoTotal');
        if (totalElement) {
            return parseFloat(totalElement.textContent.replace('$', ''));
        }
        return 0;
    },
    
    /**
     * Cambiar visualización según método de pago
     */
    togglePaymentMethod: function() {
        const metodoPago = document.getElementById('metodoPago');
        const efectivoContainer = document.getElementById('efectivoContainer');
        const botonesRapidos = document.getElementById('botonesRapidos');
        const dineroRecibido = document.getElementById('dineroRecibido');
        
        if (!metodoPago) return;
        
        const esEfectivo = metodoPago.value === 'efectivo';
        
        if (efectivoContainer) {
            efectivoContainer.style.display = esEfectivo ? 'block' : 'none';
        }
        
        if (botonesRapidos) {
            botonesRapidos.style.display = esEfectivo ? 'block' : 'none';
        }
        
        if (!esEfectivo && dineroRecibido) {
            // Para pagos electrónicos, monto exacto
            dineroRecibido.value = this.getCurrentTotal().toFixed(2);
            this.calculateChange();
        } else if (dineroRecibido) {
            dineroRecibido.value = '';
            this.calculateChange();
        }
    },
    
    /**
     * Completar la venta
     */
    complete: function() {
        const btnCompletar = document.getElementById('btnCompletarVenta');
        
        // Prevenir múltiples clics
        if (this.isProcessing || (btnCompletar && btnCompletar.disabled)) {
            return;
        }
        
        this.isProcessing = true;
        if (btnCompletar) btnCompletar.disabled = true;
        
        // Validar datos
        const metodoPago = document.getElementById('metodoPago').value;
        const dineroRecibido = parseFloat(document.getElementById('dineroRecibido').value) || 0;
        const total = this.getCurrentTotal();
        
        if (metodoPago === 'efectivo' && dineroRecibido < total) {
            UIManager.showError('El efectivo recibido es insuficiente');
            this.isProcessing = false;
            if (btnCompletar) btnCompletar.disabled = false;
            return;
        }
        
        // Detectar ventas de emergencia (productos marcados como emergencySale)
        const emergencySales = CartManager.items.filter(item => item.emergencySale);
        const emergencyProductIds = emergencySales.map(item => parseInt(item.id)); // 🔧 Asegurar que sean números enteros
        // Procesar ventas de emergencia silenciosamente por seguridad
        // NO exponer información de productos de emergencia en consola
        
        // Preparar datos para enviar
        const saleData = {
            carrito: CartManager.getCartData(),
            metodo_pago: metodoPago,
            dinero_recibido: metodoPago === 'efectivo' ? dineroRecibido : total,
            descuento: 0,
            emergency_sales: emergencyProductIds  // 🆕 Array simple de IDs de productos de emergencia
        };
        
        // Cerrar modal y mostrar loader
        const modal = bootstrap.Modal.getInstance(document.getElementById('modalCobro'));
        if (modal) modal.hide();
        
        UIManager.showLoading('Procesando venta...');
        
        // Enviar al servidor
        this.sendToServer(saleData, dineroRecibido, total);
    },
    
    /**
     * Enviar venta al servidor
     * @param {object} saleData - Datos de la venta
     * @param {number} dineroRecibido - Dinero recibido
     * @param {number} total - Total de la venta
     */
    sendToServer: function(saleData, dineroRecibido, total) {
        // Obtener URL del atributo data o construirla
        const negocioId = this.getNegocioId();
        const url = `/ventas/negocio/${negocioId}/procesar-venta/`;
        
        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': Utils.getCookie('csrftoken')
            },
            body: JSON.stringify(saleData)
        })
        .then(response => response.json())
        .then(data => {
            this.handleServerResponse(data, dineroRecibido, total);
        })
        .catch(error => {
            this.handleServerError(error);
        });
    },
    
    /**
     * Manejar respuesta del servidor
     * @param {object} data - Respuesta del servidor
     * @param {number} dineroRecibido - Dinero recibido
     * @param {number} total - Total de la venta
     */
    handleServerResponse: function(data, dineroRecibido, total) {
        this.isProcessing = false;
        
        if (data.success) {
            // Detectar si hubo ventas de emergencia en esta transacción
            const hadEmergencySales = CartManager.items.some(item => item.emergencySale);
            const emergencyItems = CartManager.items.filter(item => item.emergencySale);
            
            // Actualizar stock en la vista
            StockManager.updateAfterSale(CartManager.items);
            
            // Mostrar mensaje de éxito con callback para enfocar búsqueda
            const cambio = Math.max(0, dineroRecibido - total);
            UIManager.showSuccess({
                folio: data.folio,
                total: total,
                cambio: cambio
            }, function() {
                // LIMPIEZA SELECTIVA Y SEGURA
                // Removed for security
                
                setTimeout(() => {
                    // Limpiar elementos de SweetAlert Y Bootstrap
                    const safeSelectors = [
                        '.swal2-container',
                        '.swal2-popup', 
                        '.swal2-backdrop',
                        '.modal-backdrop'  // 🆕 También limpiar backdrops de Bootstrap
                    ];
                    
                    safeSelectors.forEach(selector => {
                        try {
                            const elements = document.querySelectorAll(selector);
                            elements.forEach(element => {
                                // Verificar que no sea parte esencial de la página
                                if (element && element.parentNode && 
                                    !element.contains(document.getElementById('searchInput')) &&
                                    !element.contains(document.querySelector('.pos-container'))) {
                                    // Removed for security
                                    element.remove();
                                }
                            });
                        } catch (e) {
                            // Ignorar errores silenciosamente
                        }
                    });
                    
                    // Limpiar clases del body (SweetAlert y Bootstrap)
                    if (document.body) {
                        const classesToRemove = [
                            'swal2-shown', 
                            'swal2-height-auto',
                            'modal-open'  // 🆕 También limpiar clase de Bootstrap
                        ];
                        
                        classesToRemove.forEach(className => {
                            document.body.classList.remove(className);
                        });
                        
                        // Restaurar overflow si está hidden
                        if (document.body.style.overflow === 'hidden') {
                            document.body.style.overflow = '';
                        }
                    }
                    
                    // Enfocar búsqueda
                    if (typeof SearchManager !== 'undefined' && SearchManager.focusInput) {
                        SearchManager.focusInput();
                        // Removed for security
                    }
                    
                }, 200);
            });
            
            // Limpiar carrito
            CartManager.clear();
        } else {
            // Rehabilitar botón
            const btnCompletar = document.getElementById('btnCompletarVenta');
            if (btnCompletar) btnCompletar.disabled = false;
            
            // Mostrar error
            UIManager.showError(data.message || 'Error al procesar la venta');
        }
    },
    
    /**
     * Manejar error del servidor
     * @param {Error} error - Error ocurrido
     */
    handleServerError: function(error) {
        this.isProcessing = false;
        
        // Rehabilitar botón
        const btnCompletar = document.getElementById('btnCompletarVenta');
        if (btnCompletar) btnCompletar.disabled = false;
        
        // Removed for security
        UIManager.showError('No se pudo conectar con el servidor. Por favor intente nuevamente.');
    },
    
    /**
     * Mostrar alerta post-venta para ventas de emergencia
     * @param {Array} emergencyItems - Items vendidos en modo emergencia
     */
    showEmergencyPostSaleAlert: function(emergencyItems) {
        setTimeout(() => {
            if (typeof Swal !== 'undefined') {
                let itemsList = emergencyItems.map(item => 
                    `• <strong>${item.name}</strong> - ${item.quantity} ${item.unit} - $${(item.price * item.quantity).toFixed(2)}`
                ).join('<br>');
                
                Swal.fire({
                    icon: 'warning',
                    title: '📋 Recordatorio: Actualizar Inventario',
                    html: `
                        <div class="text-start">
                            <p class="mb-3">Se vendieron productos sin stock registrado:</p>
                            <div class="alert alert-warning">
                                ${itemsList}
                            </div>
                            <p class="text-muted">
                                <i class="bi bi-lightbulb me-1"></i>
                                <strong>Acción requerida:</strong> Ve al módulo de inventario y actualiza el stock de estos productos.
                            </p>
                        </div>
                    `,
                    confirmButtonText: '📝 Ir a Inventario',
                    showCancelButton: true,
                    cancelButtonText: '⏰ Recordar después',
                    confirmButtonColor: '#ffc107',
                    allowOutsideClick: false,
                    backdrop: false  // SIN backdrop para evitar el fondo gris
                }).then((result) => {
                    if (result.isConfirmed) {
                        // Redirigir al módulo de inventario
                        const negocioId = this.getNegocioId();
                        if (negocioId) {
                            window.location.href = `/ventas/negocio/${negocioId}/inventario/`;
                        }
                    } else {
                        // Mostrar toast recordatorio
                        Swal.fire({
                            icon: 'info',
                            title: 'Recordatorio agregado',
                            text: 'No olvides actualizar el inventario más tarde',
                            toast: true,
                            position: 'top-end',
                            showConfirmButton: false,
                            timer: 3000,
                            backdrop: false  // SIN backdrop para evitar el fondo gris
                        });
                    }
                });
            } else {
                // Fallback sin SweetAlert
                alert(
                    'RECORDATORIO: ACTUALIZAR INVENTARIO\n\n' +
                    'Se vendieron productos sin stock registrado.\n' +
                    'Ve al módulo de inventario para actualizar el stock.'
                );
            }
        }, 5000); // Mostrar 5 segundos después del mensaje de éxito
    },
    
    /**
     * Obtener ID del negocio desde la URL o elemento
     * @returns {string} ID del negocio
     */
    getNegocioId: function() {
        // Intentar obtener de la URL
        const urlParts = window.location.pathname.split('/');
        const negocioIndex = urlParts.indexOf('negocio');
        if (negocioIndex !== -1 && urlParts[negocioIndex + 1]) {
            return urlParts[negocioIndex + 1];
        }
        
        // Intentar obtener de un elemento data
        const negocioElement = document.querySelector('[data-negocio-id]');
        if (negocioElement) {
            return negocioElement.dataset.negocioId;
        }
        
        return '';
    }
};

// Exportar para uso global
window.PaymentManager = PaymentManager;