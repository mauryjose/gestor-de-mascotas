export const API_URL = "http://127.0.0.1:8000";

export function getAuthToken() {
    return localStorage.getItem('access_token');
}

export function getUserData() {
    try {
        const userData = localStorage.getItem('user_data');
        if (!userData || userData === "undefined") return null;
        return JSON.parse(userData);
    } catch (err) {
        console.warn('Error al parsear user_data:', err);
        localStorage.removeItem('user_data');
        return null;
    }
}

export function isAuthenticated() {
    return !!getAuthToken();
}

export function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_data');
    window.location.href = '/pages/login.html';
}

export async function fetchWithAuth(url, options = {}) {
    const token = getAuthToken();
    const headers = { ...options.headers };
    if (token) headers['Authorization'] = `Bearer ${token}`;
    
    const response = await fetch(url, { ...options, headers });
    if (response.status === 401) {
        logout();
        throw new Error('Sesión expirada');
    }
    return response;
}

export function showAlert(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3`;
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `${message}<button type="button" class="btn-close" data-bs-dismiss="alert"></button>`;
    document.body.appendChild(alertDiv);
    setTimeout(() => alertDiv.remove(), 5000);
}