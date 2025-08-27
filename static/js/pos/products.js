/**
 * products.js - Gestión de productos y búsquedas
 * Sistema POS - Punto de Venta
 */

// Manejador de productos a granel
const BulkProductManager = {
    currentProduct: {},
    emergencyMode: false, // 🆕 Flag para indicar si está en modo venta de emergencia
    
    /**
     * Abrir modal para producto a granel
     * @param {number} productId - ID del producto
     * @param {string} productName - Nombre del producto
     * @param {number} productPrice - Precio por unidad
     * @param {string} unit - Unidad de medida
     * @param {number} stock - Stock disponible
     */
    open: function(productId, productName, productPrice, unit, stock) {
        // Guardar datos del producto actual
        this.currentProduct = {
            id: productId,
            name: productName,
            price: productPrice,
            unit: unit,
            stock: stock
        };
        
        // Actualizar información en el modal
        this.updateModalInfo();
        
        // Limpiar input de peso
        const weightInput = document.getElementById('productWeight');
        if (weightInput) {
            weightInput.value = '';
            this.updatePreview();
        }
        
        // Mostrar modal SIN backdrop
        const modal = new bootstrap.Modal(document.getElementById('bulkProductModal'), {
            backdrop: false,  // 🚫 Sin backdrop para evitar fondo gris
            keyboard: true    // Permitir cerrar con Escape
        });
        
        // Enfocar input cuando el modal esté listo
        const modalElement = document.getElementById('bulkProductModal');
        modalElement.addEventListener('shown.bs.modal', function() {
            weightInput.focus();
            weightInput.select();
        }, { once: true });
        
        modal.show();
    },
    
    /**
     * Actualizar información del producto en el modal
     */
    updateModalInfo: function() {
        // Verificar que currentProduct existe
        if (!this.currentProduct) {
            // Removed for security
            return;
        }
        
        const elements = {
            name: document.getElementById('bulkProductName'),
            price: document.getElementById('bulkProductPrice'),
            unit: document.getElementById('bulkProductUnit'),
            weightUnit: document.getElementById('weightUnit')
        };
        
        if (elements.name) elements.name.textContent = this.currentProduct.name || '';
        if (elements.price) elements.price.textContent = `$${(this.currentProduct.price || 0).toFixed(2)}`;
        if (elements.unit) elements.unit.textContent = (this.currentProduct.unit || 'unidad').toLowerCase();
        if (elements.weightUnit) elements.weightUnit.textContent = (this.currentProduct.unit || 'unidad').toLowerCase();
    },
    
    /**
     * Actualizar preview del cálculo
     */
    updatePreview: function() {
        const weight = parseFloat(document.getElementById('productWeight').value) || 0;
        const price = this.currentProduct.price || 0;
        const total = weight * price;
        
        // Actualizar elementos del preview
        const elements = {
            weight: document.getElementById('previewWeight'),
            price: document.getElementById('previewPrice'),
            total: document.getElementById('previewTotal')
        };
        
        if (elements.weight) {
            elements.weight.textContent = `${weight.toFixed(2)} ${this.currentProduct.unit?.toLowerCase() || 'kg'}`;
        }
        if (elements.price) elements.price.textContent = `$${price.toFixed(2)}`;
        if (elements.total) elements.total.textContent = `$${total.toFixed(2)}`;
        
        // Habilitar/deshabilitar botón de agregar
        const addButton = document.getElementById('addBulkProduct');
        if (addButton) addButton.disabled = weight <= 0;
    },
    
    /**
     * Agregar producto a granel al carrito
     */
    addToCart: function() {
        const weight = parseFloat(document.getElementById('productWeight').value);
        
        if (weight > 0) {
            // Si NO está en modo emergencia, verificar stock normal
            if (!this.emergencyMode && this.currentProduct.stock <= 0) {
                UIManager.showStockWarning(this.currentProduct.name, this.currentProduct.stock);
                return;
            }
            
            // Buscar si ya existe en el carrito
            const existingItem = CartManager.items.find(item => item.id === this.currentProduct.id);
            
            if (existingItem) {
                // Si NO está en modo emergencia, verificar límites de stock
                if (!this.emergencyMode) {
                    const totalQuantity = existingItem.quantity + weight;
                    if (totalQuantity > this.currentProduct.stock) {
                        UIManager.showStockWarning(this.currentProduct.name, this.currentProduct.stock);
                        return;
                    }
                }
                existingItem.quantity += weight;
                
                // Si está en modo emergencia, marcar como tal
                if (this.emergencyMode) {
                    existingItem.emergencySale = true;
                    existingItem.stock = -1;
                    existingItem.originalPrice = existingItem.originalPrice || existingItem.price;
                    existingItem.notes = existingItem.notes || 'Venta de emergencia - sin stock registrado';
                }
            } else {
                // Si NO está en modo emergencia, verificar peso vs stock
                if (!this.emergencyMode && weight > this.currentProduct.stock) {
                    UIManager.showStockWarning(this.currentProduct.name, this.currentProduct.stock);
                    return;
                }
                
                // Crear nuevo item
                const newItem = {
                    id: this.currentProduct.id,
                    name: this.currentProduct.name,
                    price: this.currentProduct.price,
                    quantity: weight,
                    stock: this.emergencyMode ? -1 : this.currentProduct.stock,
                    unit: this.currentProduct.unit,
                    requiresWeighing: true
                };
                
                // Si está en modo emergencia, agregar propiedades especiales
                if (this.emergencyMode) {
                    newItem.emergencySale = true;
                    newItem.originalPrice = this.currentProduct.price;
                    newItem.notes = 'Venta de emergencia - sin stock registrado';
                }
                
                CartManager.items.push(newItem);
            }
            
            CartManager.updateDisplay();
            
            // Si está en modo emergencia, mostrar alerta
            if (this.emergencyMode) {
                const emergencyItem = {
                    name: this.currentProduct.name,
                    quantity: weight,
                    price: this.currentProduct.price,
                    unit: this.currentProduct.unit
                };
                
                EmergencySaleManager.showEmergencyAlert(emergencyItem);
                
                // Resetear modo emergencia
                this.emergencyMode = false;
            } else {
                // Productos a granel normales (con stock)
                UIManager.showNotification(`${this.currentProduct.name} agregado (${weight} ${this.currentProduct.unit})`, 'success');
            }
            
            // Cerrar modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('bulkProductModal'));
            if (modal) modal.hide();
            
            // Limpiar búsqueda y regresar foco
            SearchManager.clear();
            SearchManager.focusInput();
        }
    }
};

// Manejador de búsqueda y filtros
const SearchManager = {
    selectedProductIndex: -1,
    filteredProducts: [],
    searchTimeout: null,
    
    /**
     * Filtrar productos por categoría
     * @param {string} categoryId - ID de la categoría
     */
    filterByCategory: function(categoryId) {
        // Actualizar botones activos
        document.querySelectorAll('.category-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        const activeBtn = document.querySelector(`[data-category="${categoryId}"]`);
        if (activeBtn) activeBtn.classList.add('active');
        
        // Filtrar productos
        const products = document.querySelectorAll('.product-card');
        products.forEach(product => {
            if (categoryId === 'all' || product.dataset.category === categoryId) {
                product.style.display = 'flex';
            } else {
                product.style.display = 'none';
            }
        });
    },
    
    /**
     * Buscar productos
     * @param {string} searchTerm - Término de búsqueda
     */
    search: function(searchTerm) {
        // Implementar debounce para mejorar performance
        if (this.searchTimeout) {
            clearTimeout(this.searchTimeout);
        }
        
        this.searchTimeout = setTimeout(() => {
            this.filterProducts(searchTerm);
        }, 200);
    },
    
    /**
     * Filtrar productos por término de búsqueda
     * @param {string} searchTerm - Término a buscar
     */
    filterProducts: function(searchTerm) {
        const products = document.querySelectorAll('.product-card');
        const searchLower = searchTerm.toLowerCase();
        
        // Reiniciar selección
        this.selectedProductIndex = -1;
        this.filteredProducts = [];
        
        products.forEach((product, index) => {
            const name = product.dataset.name || '';
            const code = product.dataset.code || '';
            const sku = product.dataset.sku || '';
            
            if (searchTerm === '' || 
                name.includes(searchLower) || 
                code.includes(searchLower) || 
                sku.includes(searchLower)) {
                
                product.style.display = '';
                product.classList.remove('selected');
                this.filteredProducts.push({
                    element: product,
                    originalIndex: index
                });
            } else {
                product.style.display = 'none';
                product.classList.remove('selected');
            }
        });
    },
    
    /**
     * Resaltar producto seleccionado
     * @param {number} index - Índice del producto a resaltar
     */
    highlightProduct: function(index) {
        // Quitar selección anterior
        this.filteredProducts.forEach(p => {
            p.element.classList.remove('selected');
        });
        
        if (index >= 0 && index < this.filteredProducts.length) {
            this.selectedProductIndex = index;
            const selectedElement = this.filteredProducts[index].element;
            selectedElement.classList.add('selected');
            
            // Scroll hacia el producto
            selectedElement.scrollIntoView({
                behavior: 'smooth',
                block: 'nearest',
                inline: 'nearest'
            });
        }
    },
    
    /**
     * Agregar producto seleccionado al carrito
     */
    addSelectedProduct: function() {
        if (this.selectedProductIndex >= 0 && this.selectedProductIndex < this.filteredProducts.length) {
            const selectedProduct = this.filteredProducts[this.selectedProductIndex].element;
            if (selectedProduct) selectedProduct.click();
        }
    },
    
    /**
     * Limpiar búsqueda
     */
    clear: function() {
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            searchInput.value = '';
            this.filterProducts('');
        }
    },
    
    /**
     * Enfocar input de búsqueda
     */
    focusInput: function() {
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            setTimeout(() => {
                searchInput.focus();
                searchInput.select();
            }, 100);
        }
    },
    
    /**
     * Buscar por código exacto (para lectores de código de barras)
     * @param {string} code - Código a buscar
     * @returns {boolean} True si se encontró el producto
     */
    searchByCode: function(code) {
        const products = document.querySelectorAll('.product-card');
        let found = false;
        
        products.forEach(product => {
            const productCode = product.dataset.code || '';
            const productSku = product.dataset.sku || '';
            
            if (productCode === code || productSku === code) {
                product.click();
                found = true;
            }
        });
        
        return found;
    }
};

// Manejador de stock después de ventas
const StockManager = {
    /**
     * Actualizar stock visual después de una venta
     * @param {array} soldItems - Items vendidos
     */
    updateAfterSale: function(soldItems) {
        soldItems.forEach(item => {
            const productCards = document.querySelectorAll('.product-card');
            
            productCards.forEach(card => {
                // Usar data-product-id en lugar de onclick
                const productId = card.dataset.productId;
                
                if (productId && parseInt(productId) === parseInt(item.id)) {
                    // Obtener stock actual del data attribute
                    const currentStock = parseFloat(card.dataset.productStock || 0);
                    const newStock = Math.max(0, currentStock - item.quantity);
                    
                    // Actualizar data-product-stock
                    card.dataset.productStock = newStock.toString();
                    
                    // Actualizar indicador visual
                    this.updateStockBadge(card, newStock);
                    
                    // Actualizar estilos y accesibilidad
                    if (newStock === 0) {
                        card.classList.add('product-out-of-stock');
                        card.style.opacity = '0.6';
                    } else if (newStock <= 5) {
                        card.classList.add('product-low-stock');
                    }
                }
            });
        });
    },
    
    /**
     * Actualizar badge de stock
     * @param {HTMLElement} card - Elemento del producto
     * @param {number} newStock - Nuevo stock
     */
    updateStockBadge: function(card, newStock) {
        const stockBadge = card.querySelector('.product-stock');
        if (stockBadge) {
            stockBadge.textContent = Math.floor(newStock).toString();
            
            // Actualizar clases según nivel
            stockBadge.classList.remove('low', 'out');
            if (newStock === 0) {
                stockBadge.classList.add('out');
            } else if (newStock <= 5) {
                stockBadge.classList.add('low');
            }
        }
    }
};

// Exportar para uso global
window.BulkProductManager = BulkProductManager;
window.SearchManager = SearchManager;
window.StockManager = StockManager;