// Sistema de notificaciones toast global
window.showToast = function(message, type = 'success') {
    // Crear contenedor si no existe
    let toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container';
        toastContainer.id = 'toastContainer';
        document.body.appendChild(toastContainer);
    }
    
    const toastId = 'toast-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
    
    const toastHtml = `
        <div class="toast-custom ${type === 'error' ? 'error' : ''}" id="${toastId}">
            <div class="toast-header-custom">
                <div class="toast-title">
                    <i class="bi ${type === 'success' ? 'bi-check-circle-fill text-success' : 'bi-exclamation-triangle-fill text-danger'}"></i>
                    ${type === 'success' ? 'Éxito' : 'Error'}
                </div>
                <button class="toast-close" onclick="hideToast('${toastId}')">×</button>
            </div>
            <div class="toast-body-custom">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('afterbegin', toastHtml);
    
    // Mostrar toast con animación
    const toast = document.getElementById(toastId);
    if (toast) {
        setTimeout(() => {
            toast.classList.add('show');
        }, 100);
        
        // Auto-ocultar después de 4 segundos
        setTimeout(() => {
            hideToast(toastId);
        }, 4000);
    }
};

window.hideToast = function(toastId) {
    const toast = document.getElementById(toastId);
    if (toast) {
        toast.classList.remove('show');
        setTimeout(() => {
            toast.remove();
        }, 300);
    }
};