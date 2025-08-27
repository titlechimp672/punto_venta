/**
 * CATÁLOGO MAESTRO - JavaScript Module
 * Gestión de búsqueda en tiempo real, formularios y validaciones
 */

class CatalogoMaestro {
    constructor(config = {}) {
        this.config = {
            searchDelay: 300,
            minSearchLength: 2,
            toastDuration: 5000,
            barcodeMinLength: 8,  // Mínimo de caracteres para código de barras
            barcodeMaxLength: 20, // Máximo de caracteres para código de barras
            scannerTimeout: 100,  // Tiempo máximo entre teclas para detectar scanner
            ...config
        };
        
        this.searchTimeout = null;
        this.contenidoInicial = '';
        this.isSearching = false;
        this.lastKeyTime = 0;
        this.scannerBuffer = '';
        this.scannerTimeout = null;
        
        this.init();
    }
    
    init() {
        this.cacheDOMElements();
        this.bindEvents();
        this.saveInitialContent();
    }
    
    cacheDOMElements() {
        this.elements = {
            searchInput: document.getElementById('search_input'),
            loadingSpinner: document.getElementById('loading_spinner'),
            resultsContainer: document.getElementById('results_container'),
            searchResults: document.getElementById('search_results'),
            toastContainer: document.getElementById('toastContainer'),
            agregarModal: document.getElementById('agregarProductoModal'),
            crearModal: document.getElementById('crearProductoModal'),
            agregarForm: document.getElementById('agregarProductoForm'),
            crearForm: document.getElementById('crearProductoForm'),
            catalogoSelect: document.getElementById('catalogoSelect')
        };
    }
    
    bindEvents() {
        // Event delegation para todos los elementos con data-action
        document.addEventListener('click', (e) => this.handleDocumentClick(e));
        document.addEventListener('input', (e) => this.handleDocumentInput(e));
        document.addEventListener('change', (e) => this.handleDocumentChange(e));
        
        // Eventos de teclado para el scanner
        if (this.elements.searchInput) {
            this.elements.searchInput.addEventListener('keydown', (e) => this.handleKeydown(e));
        }
        
        // Formulario agregar producto
        if (this.elements.agregarForm) {
            this.elements.agregarForm.addEventListener('submit', (e) => this.handleAgregarProducto(e));
        }
        
        // Formulario crear producto
        if (this.elements.crearForm) {
            this.elements.crearForm.addEventListener('submit', (e) => this.handleCrearProducto(e));
        }
        
        // Event listeners de modales
        this.bindModalEvents();
    }
    
    handleKeydown(e) {
        // Enter - procesar búsqueda o código de barras
        if (e.key === 'Enter') {
            e.preventDefault();
            const value = e.target.value.trim();
            
            if (value) {
                // Si parece un código de barras, buscar directamente
                if (this.isBarcode(value)) {
                    this.searchByBarcode(value);
                } else if (value.length >= this.config.minSearchLength) {
                    // Búsqueda normal
                    this.performSearch(value);
                }
            }
        }
    }
    
    handleDocumentClick(e) {
        const target = e.target.closest('[data-action]');
        if (!target) {
            this.handleOutsideClick(e);
            return;
        }
        
        const action = target.dataset.action;
        
        switch(action) {
            case 'add-product':
                const productoId = target.dataset.productoId;
                const nombre = target.dataset.productoNombre;
                const requierePesaje = target.dataset.requierePesaje === 'true';
                const unidad = target.dataset.unidadMedida;
                this.mostrarModalAgregar(productoId, nombre, requierePesaje, unidad);
                break;
            case 'create-product':
                const searchTerm = target.dataset.searchTerm;
                this.crearProductoPersonalizado(searchTerm);
                break;
        }
    }
    
    handleDocumentInput(e) {
        const target = e.target;
        if (!target.dataset.action) return;
        
        const action = target.dataset.action;
        
        switch(action) {
            case 'search-realtime':
                // Detectar si es entrada de scanner o tipeo normal
                if (target.dataset.scannerInput) {
                    this.handleScannerInput(e);
                } else {
                    this.buscarEnTiempoReal();
                }
                break;
        }
    }
    
    handleScannerInput(e) {
        const currentTime = Date.now();
        const timeDiff = currentTime - this.lastKeyTime;
        
        // Si pasa muy poco tiempo entre teclas, probablemente es un scanner
        if (timeDiff < this.config.scannerTimeout) {
            // Acumular en buffer
            this.scannerBuffer = e.target.value;
            
            // Limpiar timeout anterior
            clearTimeout(this.scannerTimeout);
            
            // Configurar nuevo timeout para procesar
            this.scannerTimeout = setTimeout(() => {
                this.processScannerInput();
            }, this.config.scannerTimeout);
        } else {
            // Es tipeo normal, buscar normalmente
            this.scannerBuffer = '';
            this.buscarEnTiempoReal();
        }
        
        this.lastKeyTime = currentTime;
    }
    
    processScannerInput() {
        const input = this.elements.searchInput;
        const value = input.value.trim();
        
        // Verificar si parece un código de barras
        if (this.isBarcode(value)) {
            console.log('Código de barras detectado:', value);
            
            // Buscar inmediatamente por código exacto
            this.searchByBarcode(value);
        } else {
            // No es código de barras, hacer búsqueda normal
            this.buscarEnTiempoReal();
        }
        
        // Limpiar buffer
        this.scannerBuffer = '';
    }
    
    isBarcode(value) {
        // Verificar si el valor parece un código de barras
        // - Solo números o alfanumérico con formato específico
        // - Longitud entre 8 y 20 caracteres
        // - Sin espacios
        
        if (!value || value.length < this.config.barcodeMinLength || 
            value.length > this.config.barcodeMaxLength) {
            return false;
        }
        
        // Verificar que no tenga espacios
        if (value.includes(' ')) {
            return false;
        }
        
        // Verificar si es principalmente numérico (permitir algunos caracteres alfanuméricos)
        const numericCount = (value.match(/\d/g) || []).length;
        const ratio = numericCount / value.length;
        
        return ratio >= 0.7; // Al menos 70% números
    }
    
    async searchByBarcode(barcode) {
        if (this.isSearching) return;
        
        this.isSearching = true;
        this.showLoadingSpinner();
        
        try {
            const baseUrl = window.catalogoConfig.searchUrl;
            const url = `${baseUrl}?q=${encodeURIComponent(barcode)}&exact=true`;
            console.log('Buscando código de barras:', url);
            
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'X-CSRFToken': window.catalogoConfig.csrfToken
                }
            });
            
            if (!response.ok) throw new Error('Network response was not ok');
            
            const data = await response.json();
            
            // Si encontramos exactamente un producto, mostrar modal directamente
            if (data.productos && data.productos.length === 1) {
                const producto = data.productos[0];
                
                // Verificar si ya está configurado
                if (data.productos_configurados && data.productos_configurados.includes(producto.id)) {
                    this.showToast('Este producto ya está configurado en tu negocio', 'warning');
                    this.mostrarResultadosBusqueda(data, barcode);
                } else {
                    // Mostrar modal directamente para agregar
                    this.mostrarModalAgregar(
                        producto.id, 
                        producto.nombre_comercial, 
                        producto.requiere_pesaje, 
                        producto.unidad_medida
                    );
                    
                    // Limpiar el campo de búsqueda
                    this.elements.searchInput.value = '';
                    
                    // Mostrar notificación
                    this.showToast(`Producto encontrado: ${producto.nombre_comercial}`, 'success');
                }
            } else if (data.productos && data.productos.length > 1) {
                // Múltiples coincidencias, mostrar resultados
                this.mostrarResultadosBusqueda(data, barcode);
                this.showToast(`Se encontraron ${data.productos.length} productos`, 'info');
            } else {
                // No se encontró el producto
                this.mostrarResultadosBusqueda(data, barcode);
                
                // Ofrecer crear producto con ese código de barras
                setTimeout(() => {
                    if (confirm(`No se encontró un producto con el código ${barcode}. \u00bfDesea crear uno nuevo?`)) {
                        this.crearProductoConCodigoBarras(barcode);
                    }
                }, 500);
            }
            
        } catch (error) {
            console.error('Error buscando por código de barras:', error);
            this.showSearchError();
        } finally {
            this.hideLoadingSpinner();
            this.isSearching = false;
        }
    }
    
    handleDocumentChange(e) {
        const target = e.target;
        if (!target.dataset.action) return;
        
        const action = target.dataset.action;
        
        switch(action) {
            case 'toggle-mayoreo':
                this.toggleMayoreo();
                break;
            case 'catalogo-change':
                this.handleCatalogoChange(e);
                break;
        }
    }
    
    bindModalEvents() {
        if (this.elements.agregarModal) {
            this.elements.agregarModal.addEventListener('shown.bs.modal', () => {
                this.elements.agregarModal.removeAttribute('aria-hidden');
            });
            
            this.elements.agregarModal.addEventListener('hidden.bs.modal', () => {
                this.elements.agregarModal.setAttribute('aria-hidden', 'true');
                // No limpiar automáticamente - conservar valores para siguiente apertura
            });
        }
    }
    
    saveInitialContent() {
        if (this.elements.resultsContainer) {
            this.contenidoInicial = this.elements.resultsContainer.innerHTML;
        }
    }
    
    // BÚSQUEDA EN TIEMPO REAL
    buscarEnTiempoReal() {
        if (!this.elements.searchInput || !this.elements.resultsContainer) return;
        
        const searchTerm = this.elements.searchInput.value.trim();
        
        // Limpiar timeout anterior
        clearTimeout(this.searchTimeout);
        
        // Si no hay término de búsqueda, restaurar contenido inicial
        if (searchTerm.length < this.config.minSearchLength) {
            this.restaurarContenidoInicial();
            return;
        }
        
        // Prevenir búsquedas múltiples
        if (this.isSearching) return;
        
        // Mostrar spinner después de delay
        this.searchTimeout = setTimeout(() => {
            this.performSearch(searchTerm);
        }, this.config.searchDelay);
    }
    
    async performSearch(searchTerm) {
        if (this.isSearching) return;
        
        this.isSearching = true;
        this.showLoadingSpinner();
        
        try {
            const baseUrl = window.catalogoConfig.searchUrl;
            const url = `${baseUrl}?q=${encodeURIComponent(searchTerm)}`;
            console.log('Performing search with URL:', url);
            
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'X-CSRFToken': window.catalogoConfig.csrfToken
                }
            });
            
            if (!response.ok) throw new Error('Network response was not ok');
            
            const data = await response.json();
            this.mostrarResultadosBusqueda(data, searchTerm);
            
        } catch (error) {
            console.error('Error en búsqueda:', error);
            this.showSearchError();
        } finally {
            this.hideLoadingSpinner();
            this.isSearching = false;
        }
    }
    
    showLoadingSpinner() {
        if (this.elements.loadingSpinner) {
            this.elements.loadingSpinner.classList.remove('hidden');
        }
    }
    
    hideLoadingSpinner() {
        if (this.elements.loadingSpinner) {
            this.elements.loadingSpinner.classList.add('hidden');
        }
    }
    
    showSearchError() {
        if (this.elements.resultsContainer) {
            const errorHTML = `
                <div class="search-result-item text-danger" role="alert">
                    <div class="text-center">
                        <i class="bi bi-exclamation-triangle me-2" aria-hidden="true"></i>Error al buscar productos
                    </div>
                </div>
            `;
            
            if (typeof DOMPurify !== 'undefined') {
                this.elements.resultsContainer.innerHTML = DOMPurify.sanitize(errorHTML);
            } else {
                this.elements.resultsContainer.innerHTML = this.sanitizeHTML(errorHTML);
            }
        }
    }
    
    restaurarContenidoInicial() {
        if (this.elements.resultsContainer && this.contenidoInicial) {
            this.elements.resultsContainer.innerHTML = this.contenidoInicial;
        }
    }
    
    // MANEJO DE RESULTADOS DE BÚSQUEDA
    mostrarResultadosBusqueda(data, searchTerm) {
        if (!this.elements.resultsContainer) return;
        
        let html = '';
        
        if (data.productos && data.productos.length > 0) {
            html = this.buildSearchResultsHTML(data, searchTerm);
        } else {
            html = this.buildNoResultsHTML(searchTerm);
        }
        
        // Usar DOMPurify si está disponible
        if (typeof DOMPurify !== 'undefined') {
            this.elements.resultsContainer.innerHTML = DOMPurify.sanitize(html);
        } else {
            this.elements.resultsContainer.innerHTML = this.sanitizeHTML(html);
        }
    }
    
    buildSearchResultsHTML(data, searchTerm) {
        const headerHTML = `
            <div class="mb-3">
                <h5 class="mb-0">Resultados de búsqueda para: "${this.escapeHTML(searchTerm)}"</h5>
                <p class="text-muted mb-0">Encontrados ${data.productos.length} producto(s)</p>
            </div>
        `;
        
        const productsHTML = data.productos.map(producto => this.buildProductItemHTML(producto, data.productos_configurados)).join('');
        
        return headerHTML + productsHTML;
    }
    
    buildProductItemHTML(producto, productosConfigurados) {
        const yaConfigurado = productosConfigurados.includes(producto.id);
        const itemClass = yaConfigurado ? 'search-result-item already-configured disabled-cursor' : 'search-result-item';
        const actionData = yaConfigurado ? '' : `data-action="add-product" data-producto-id="${producto.id}"`;
        
        const codigoBarras = producto.codigo_barras ? `<strong>Código de Barras:</strong> ${this.escapeHTML(producto.codigo_barras)} | ` : '';
        const marca = producto.marca ? `<strong>Marca:</strong> ${this.escapeHTML(producto.marca)} | ` : '';
        const contenido = producto.contenido ? ` | <strong>Contenido:</strong> ${this.escapeHTML(producto.contenido)}` : '';
        const unidadMedida = producto.unidad_medida ? ` | <strong>Unidad:</strong> ${this.escapeHTML(producto.unidad_medida)}` : '';
        
        const actionButton = !yaConfigurado ? `
            <div class="mt-2">
                <button class="btn btn-primary btn-sm" type="button" aria-label="Agregar ${this.escapeHTML(producto.nombre_comercial)} a mi negocio">
                    <i class="bi bi-plus me-1" aria-hidden="true"></i>Agregar a mi negocio
                </button>
            </div>
        ` : '';
        
        return `
            <div class="${itemClass}" ${actionData}
                 data-producto-nombre="${this.escapeHTML(producto.nombre_comercial)}"
                 data-requiere-pesaje="${producto.requiere_pesaje}"
                 data-unidad-medida="${this.escapeHTML(producto.unidad_medida)}">
                <div class="search-result-header">
                    <div class="search-result-name">${this.escapeHTML(producto.nombre_comercial)}</div>
                    <div class="search-result-code">${this.escapeHTML(producto.codigo_global)}</div>
                </div>
                <div class="search-result-details">
                    ${codigoBarras}${marca}<strong>Categoría:</strong> ${this.escapeHTML(producto.categoria)}${contenido}${unidadMedida}
                </div>
                ${actionButton}
            </div>
        `;
    }
    
    buildNoResultsHTML(searchTerm) {
        return `
            <div class="mb-3">
                <h5 class="mb-0">No se encontraron productos</h5>
                <p class="text-muted mb-0">No hay productos que coincidan con: "${this.escapeHTML(searchTerm)}"</p>
            </div>
            <div class="search-result-item create-product-option" data-action="create-product" data-search-term="${this.escapeHTML(searchTerm)}">
                <div class="search-result-header">
                    <div class="search-result-name">
                        <i class="bi bi-plus-circle me-2" aria-hidden="true"></i>Crear "${this.escapeHTML(searchTerm)}"
                    </div>
                </div>
                <div class="search-result-details">
                    Producto no encontrado en catálogo maestro - Crear producto personalizado
                </div>
                <div class="mt-2">
                    <button class="btn btn-success btn-sm" type="button" aria-label="Crear producto personalizado">
                        <i class="bi bi-plus-circle me-1" aria-hidden="true"></i>Crear producto personalizado
                    </button>
                </div>
            </div>
        `;
    }
    
    // Ya no necesitamos bindSearchResultEvents porque usamos event delegation
    
    handleOutsideClick(event) {
        if (!this.elements.searchInput || !this.elements.searchResults) return;
        
        if (!this.elements.searchInput.contains(event.target) && 
            !this.elements.searchResults.contains(event.target)) {
            
            if (this.elements.searchInput.value.trim().length < this.config.minSearchLength) {
                this.restaurarContenidoInicial();
            }
        }
    }
    
    // FORMULARIO AGREGAR PRODUCTO
    async handleAgregarProducto(e) {
        e.preventDefault();
        
        // Marcar que se intentó enviar para mostrar validación
        this.elements.agregarModal.classList.add('form-submitted');
        
        const formData = new FormData(e.target);
        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        this.setButtonLoading(submitBtn, 'Agregando...');
        
        try {
            const response = await fetch(window.catalogoConfig.agregarUrl, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': window.catalogoConfig.csrfToken
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.handleAgregarSuccess(data, formData);
            } else {
                this.showToast(data.message, 'error');
            }
            
        } catch (error) {
            console.error('Error:', error);
            this.showToast('Error al agregar el producto. Inténtalo nuevamente.', 'error');
        } finally {
            this.resetButton(submitBtn, originalText);
        }
    }
    
    handleAgregarSuccess(data, formData) {
        // Marcar producto como agregado en la interfaz
        const productoId = formData.get('producto_maestro_id');
        const productoCard = document.querySelector(`[data-producto-id="${productoId}"]`);
        if (productoCard) {
            productoCard.classList.add('already-configured');
        }
        
        // Limpiar y cerrar modal
        this.limpiarFormularioModal();
        const modalInstance = bootstrap.Modal.getInstance(this.elements.agregarModal);
        if (modalInstance) modalInstance.hide();
        
        // Mostrar éxito
        this.showToast(data.message, 'success');
    }
    
    // FORMULARIO CREAR PRODUCTO
    async handleCrearProducto(e) {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        const submitBtn = e.target.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        this.setButtonLoading(submitBtn, 'Creando...');
        
        try {
            const response = await fetch(window.catalogoConfig.crearUrl, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': window.catalogoConfig.csrfToken
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                const modalInstance = bootstrap.Modal.getInstance(this.elements.crearModal);
                if (modalInstance) modalInstance.hide();
                
                this.showToast(data.message, 'success');
                
                // Redirigir después de un delay
                setTimeout(() => {
                    window.location.href = window.catalogoConfig.productosUrl;
                }, 1500);
            } else {
                this.showToast(data.message, 'error');
            }
            
        } catch (error) {
            console.error('Error:', error);
            this.showToast('Error al crear el producto. Inténtalo nuevamente.', 'error');
        } finally {
            this.resetButton(submitBtn, originalText);
        }
    }
    
    // FILTROS CASCADA
    handleCatalogoChange(e) {
        const catalogoId = e.target.value;
        
        // Limpiar departamentos y categorías
        const departamentoSelect = document.getElementById('departamentoSelect');
        if (departamentoSelect) {
            departamentoSelect.innerHTML = '<option value="">Todos</option>';
        }
        
        if (catalogoId && e.target.form) {
            e.target.form.submit();
        }
    }
    
    // MODALES Y FORMULARIOS
    mostrarModalAgregar(productoId, productoNombre, requierePesaje, unidadMedida) {
        // Solo limpiar si es un producto diferente o es la primera vez
        const currentProductoId = document.getElementById('producto_maestro_id').value;
        if (currentProductoId !== productoId.toString()) {
            this.limpiarFormularioModal();
        }
        
        document.getElementById('producto_maestro_id').value = productoId;
        document.getElementById('producto_nombre').textContent = productoNombre;
        
        // Resetear mayoreo solo si estamos limpiando el formulario
        if (currentProductoId !== productoId.toString()) {
            const activarMayoreo = document.getElementById('activarMayoreo');
            if (activarMayoreo) {
                activarMayoreo.checked = false;
                this.toggleMayoreo();
            }
        }
        
        // Siempre configurar campos de stock (esto ahora preserva valores existentes)
        this.configureStockFields(requierePesaje, unidadMedida);
        
        const modal = new bootstrap.Modal(this.elements.agregarModal);
        modal.show();
    }
    
    crearProductoPersonalizado(searchTerm) {
        this.limpiarFormularioCrear();
        
        if (searchTerm) {
            const nombreInput = document.getElementById('nombre_comercial_crear');
            const codigoInput = document.getElementById('codigo_barras_crear');
            
            if (nombreInput) nombreInput.value = searchTerm;
            
            // Si parece código de barras, ponerlo en el campo correspondiente
            if (this.isBarcode(searchTerm)) {
                if (codigoInput) codigoInput.value = searchTerm;
                if (nombreInput) nombreInput.value = '';
            }
        }
        
        const modal = new bootstrap.Modal(this.elements.crearModal);
        modal.show();
    }
    
    crearProductoConCodigoBarras(barcode) {
        this.limpiarFormularioCrear();
        
        const codigoInput = document.getElementById('codigo_barras_crear');
        const nombreInput = document.getElementById('nombre_comercial_crear');
        
        if (codigoInput) {
            codigoInput.value = barcode;
            codigoInput.readOnly = true; // Hacer el campo de solo lectura
        }
        
        if (nombreInput) {
            nombreInput.focus(); // Enfocar el campo de nombre
        }
        
        // Mostrar mensaje informativo
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-info mb-3';
        alertDiv.innerHTML = `
            <i class="bi bi-upc-scan me-2" aria-hidden="true"></i>
            <strong>Código de barras escaneado:</strong> ${barcode}
            <br>Por favor complete los datos del producto.
        `;
        
        const modalBody = this.elements.crearModal.querySelector('.modal-body');
        const existingAlert = modalBody.querySelector('.alert-info');
        if (existingAlert) {
            existingAlert.replaceWith(alertDiv);
        } else {
            modalBody.insertBefore(alertDiv, modalBody.firstChild);
        }
        
        const modal = new bootstrap.Modal(this.elements.crearModal);
        modal.show();
    }
    
    limpiarFormularioModal() {
        if (!this.elements.agregarForm) return;
        
        const form = this.elements.agregarForm;
        const modal = this.elements.agregarModal;
        
        // Resetear formulario
        form.reset();
        form.classList.remove('was-validated');
        modal.classList.remove('form-submitted');
        
        // Limpiar validaciones
        this.clearFormValidation(form);
        
        // Restaurar valores por defecto
        setTimeout(() => {
            this.setDefaultValues();
        }, 50);
    }
    
    limpiarFormularioCrear() {
        if (!this.elements.crearForm) return;
        
        const form = this.elements.crearForm;
        form.reset();
        form.classList.remove('was-validated');
        
        this.clearFormValidation(form);
        
        // Valores por defecto
        const aplicaIva = document.getElementById('aplica_iva_crear');
        const stockInicial = document.getElementById('stock_inicial_crear');
        const stockMinimo = document.getElementById('stock_minimo_crear');
        
        if (aplicaIva) aplicaIva.checked = true;
        if (stockInicial) stockInicial.value = '0';
        if (stockMinimo) stockMinimo.value = '5';
    }
    
    clearFormValidation(form) {
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.classList.remove('is-valid', 'is-invalid');
            input.setCustomValidity('');
        });
        
        // Remover mensajes de validación
        const feedbacks = form.querySelectorAll('.invalid-feedback, .valid-feedback');
        feedbacks.forEach(feedback => feedback.remove());
    }
    
    setDefaultValues() {
        const cantidadMayoreo = document.getElementById('cantidad_mayoreo');
        const activarMayoreo = document.getElementById('activarMayoreo');
        
        // Solo resetear valores de mayoreo y cantidad mayoreo 
        // Los valores de stock se manejan en configureStockFields
        if (cantidadMayoreo) cantidadMayoreo.value = '12';
        if (activarMayoreo) {
            activarMayoreo.checked = false;
            this.toggleMayoreo();
        }
    }
    
    toggleMayoreo() {
        const checkbox = document.getElementById('activarMayoreo');
        const precioDiv = document.getElementById('precioMayoreoDiv');
        const cantidadDiv = document.getElementById('cantidadMayoreoDiv');
        const precioInput = document.getElementById('precio_mayoreo');
        const cantidadInput = document.getElementById('cantidad_mayoreo');
        
        if (!checkbox) return;
        
        if (checkbox.checked) {
            if (precioDiv) precioDiv.classList.remove('hidden');
            if (cantidadDiv) cantidadDiv.classList.remove('hidden');
        } else {
            if (precioDiv) precioDiv.classList.add('hidden');
            if (cantidadDiv) cantidadDiv.classList.add('hidden');
            if (precioInput) precioInput.value = '';
            if (cantidadInput) cantidadInput.value = '12';
        }
    }
    
    configureStockFields(requierePesaje, unidadMedida) {
        const stockInicialInput = document.getElementById('stock_inicial');
        const stockMinimoInput = document.getElementById('stock_minimo_modal');
        const stockInicialHelp = document.getElementById('stock_inicial_help');
        const stockMinimoHelp = document.getElementById('stock_minimo_help');
        
        if (!stockInicialInput || !stockMinimoInput) return;
        
        // Preservar valores actuales antes de cambiar configuración
        const currentStockInicial = stockInicialInput.value;
        const currentStockMinimo = stockMinimoInput.value;
        
        // Configurar step según el tipo de producto
        if (requierePesaje) {
            stockInicialInput.step = '0.01';
            stockMinimoInput.step = '0.01';
            
            // Solo establecer valores por defecto si están realmente vacíos
            if (!currentStockInicial || currentStockInicial === '') {
                stockInicialInput.value = '0.00';
            } else if (currentStockInicial === '0') {
                // Convertir '0' a '0.00' para productos a granel
                stockInicialInput.value = '0.00';
            }
            
            if (!currentStockMinimo || currentStockMinimo === '') {
                stockMinimoInput.value = '5.00';
            } else if (currentStockMinimo === '5' || !currentStockMinimo.includes('.')) {
                // Asegurar formato decimal para stock mínimo
                stockMinimoInput.value = parseFloat(currentStockMinimo).toFixed(2);
            }
        } else {
            stockInicialInput.step = '1';
            stockMinimoInput.step = '1';
            
            // Solo establecer valores por defecto si están realmente vacíos
            if (!currentStockInicial || currentStockInicial === '') {
                stockInicialInput.value = '0';
            } else if (currentStockInicial.includes('.')) {
                // Convertir decimales a enteros para productos por pieza
                stockInicialInput.value = Math.floor(parseFloat(currentStockInicial)).toString();
            }
            
            if (!currentStockMinimo || currentStockMinimo === '') {
                stockMinimoInput.value = '5';
            } else if (currentStockMinimo.includes('.')) {
                // Convertir decimales a enteros para productos por pieza
                stockMinimoInput.value = Math.floor(parseFloat(currentStockMinimo)).toString();
            }
        }
        
        // Actualizar textos de ayuda
        if (stockInicialHelp) {
            stockInicialHelp.textContent = `Cantidad inicial en ${unidadMedida.toLowerCase()}`;
        }
        if (stockMinimoHelp) {
            stockMinimoHelp.textContent = `Cantidad mínima en ${unidadMedida.toLowerCase()} antes de alerta`;
        }
    }
    
    // UTILIDADES
    setButtonLoading(button, text) {
        button.disabled = true;
        button.innerHTML = `<i class="bi bi-hourglass-split me-2"></i>${text}`;
    }
    
    resetButton(button, originalText) {
        button.disabled = false;
        button.innerHTML = originalText;
    }
    
    showToast(message, type = 'success') {
        if (!this.elements.toastContainer) return;
        
        const toastElement = document.createElement('div');
        toastElement.className = `toast-custom ${type === 'error' ? 'error' : ''}`;
        
        const icon = type === 'error' ? 'exclamation-triangle' : 'check-circle';
        const title = type === 'error' ? 'Error' : 'Éxito';
        
        toastElement.innerHTML = `
            <div class="toast-header-custom">
                <div class="toast-title">
                    <i class="bi bi-${icon} me-2"></i>${title}
                </div>
                <button type="button" class="toast-close" data-action="close">×</button>
            </div>
            <div class="toast-body-custom">${this.escapeHTML(message)}</div>
        `;
        
        // Event listener para cerrar
        const closeBtn = toastElement.querySelector('[data-action="close"]');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                toastElement.classList.remove('show');
                setTimeout(() => toastElement.remove(), 300);
            });
        }
        
        this.elements.toastContainer.appendChild(toastElement);
        
        // Mostrar toast
        setTimeout(() => toastElement.classList.add('show'), 100);
        
        // Auto-remover
        setTimeout(() => {
            if (toastElement.parentElement) {
                toastElement.classList.remove('show');
                setTimeout(() => toastElement.remove(), 300);
            }
        }, this.config.toastDuration);
    }
    
    // SEGURIDAD - Sanitización
    escapeHTML(str) {
        if (typeof str !== 'string') return '';
        
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
    
    sanitizeHTML(html) {
        // Usar DOMPurify si está disponible, sino usar sanitización básica
        if (typeof DOMPurify !== 'undefined') {
            return DOMPurify.sanitize(html, {
                ALLOWED_TAGS: ['div', 'span', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'em', 'i', 'b', 'button', 'small'],
                ALLOWED_ATTR: ['class', 'id', 'data-action', 'data-producto-id', 'data-producto-nombre', 'data-requiere-pesaje', 'data-unidad-medida', 'data-search-term', 'type', 'aria-label', 'aria-hidden', 'role']
            });
        }
        
        // Fallback para sanitización básica
        return html
            .replace(/<script[^>]*>.*?<\/script>/gi, '')
            .replace(/javascript:/gi, '')
            .replace(/on\w+=/gi, '');
    }
}

// Ya no necesitamos funciones globales porque usamos event delegation

// Inicialización
document.addEventListener('DOMContentLoaded', function() {
    // Configuración global que debe ser definida en el template
    if (typeof window.catalogoConfig === 'undefined') {
        console.error('catalogoConfig no está definido. Asegúrate de definirlo en el template.');
        return;
    }
    
    console.log('CatalogoMaestro - Configuración cargada:', window.catalogoConfig);
    window.catalogoMaestroInstance = new CatalogoMaestro();
    console.log('CatalogoMaestro - Instancia creada exitosamente');
});