/* Main JavaScript file for punto_venta project */

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Initialize tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // Initialize form validation
    initializeFormValidation();
    
    // Initialize accessibility improvements
    initializeAccessibility();
}

function initializeFormValidation() {
    // Add visual feedback for form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

function initializeAccessibility() {
    // Fix modals with focus issues
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('shown.bs.modal', function() {
            // Remove aria-hidden when modal is shown
            this.removeAttribute('aria-hidden');
            
            // Focus on first focusable element
            const focusable = this.querySelector('input, button, select, textarea, [tabindex]:not([tabindex="-1"])');
            if (focusable) {
                focusable.focus();
            }
        });
        
        modal.addEventListener('hidden.bs.modal', function() {
            // Add aria-hidden when modal is hidden
            this.setAttribute('aria-hidden', 'true');
        });
    });
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('es-MX', {
        style: 'currency',
        currency: 'MXN'
    }).format(amount);
}

function formatNumber(number, decimals = 2) {
    return parseFloat(number).toFixed(decimals);
}

// Loading state management
function showLoading(element) {
    if (element) {
        element.classList.add('loading');
        element.disabled = true;
    }
}

function hideLoading(element) {
    if (element) {
        element.classList.remove('loading');
        element.disabled = false;
    }
}

// Form utilities
function resetForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.reset();
        form.classList.remove('was-validated');
    }
}

function validateRequired(element) {
    if (!element.value.trim()) {
        element.setCustomValidity('Este campo es requerido');
        return false;
    } else {
        element.setCustomValidity('');
        return true;
    }
}

// Export functions for global use
window.formatCurrency = formatCurrency;
window.formatNumber = formatNumber;
window.showLoading = showLoading;
window.hideLoading = hideLoading;
window.resetForm = resetForm;
window.validateRequired = validateRequired;