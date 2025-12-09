import { isAuthenticated, getUserData, logout } from '../config.js';

export function renderNavbar() {
    const isAuth = isAuthenticated();
    const userData = getUserData();
    const currentPath = window.location.pathname;

    const isPublicRoute = (
        currentPath === '/' ||
        currentPath === '/index.html' ||
        currentPath === '/pages/servicios.html' ||
        currentPath === '/pages/equipo.html' ||
        currentPath === '/pages/contacto.html' ||
        currentPath === '/pages/login.html' ||
        currentPath === '/pages/register.html' ||
        currentPath === '/pages/verificar-email.html'
    );

    const publicLinks = isPublicRoute ? `
        <li class="nav-item">
            <a class="nav-link" href="/index.html">
                <i class="bi bi-house me-1"></i>Inicio
            </a>
        </li>
        <li class="nav-item">
            <a class="nav-link" href="/pages/servicios.html">
                <i class="bi bi-briefcase me-1"></i>Servicios
            </a>
        </li>
        <li class="nav-item">
            <a class="nav-link" href="/pages/equipo.html">
                <i class="bi bi-people me-1"></i>Nuestro Equipo
            </a>
        </li>
        <li class="nav-item">
            <a class="nav-link" href="/pages/contacto.html">
                <i class="bi bi-envelope me-1"></i>Contacto
            </a>
        </li>
    ` : '';

    const navbarHTML = `
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary shadow">
            <div class="container-fluid">
                <a class="navbar-brand fw-bold" href="/index.html">
                    Pet Manager
                </a>

                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto align-items-lg-center">
                        ${publicLinks}

                        ${isAuth ? `
                            ${userData?.role === 'owner' ? `
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/mis-mascotas.html">
                                        <i class="bi bi-heart me-1"></i>Mis Mascotas
                                    </a>
                                </li>
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/mis-citas.html">
                                        <i class="bi bi-calendar-check me-1"></i>Mis Citas
                                    </a>
                                </li>
                            ` : ''}
                            ${userData?.role === 'veterinarian' ? `
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/mascotas.html">
                                        <i class="bi bi-heart-pulse me-1"></i>Mascotas
                                    </a>
                                </li>
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/citas.html">
                                        <i class="bi bi-calendar3 me-1"></i>Citas
                                    </a>
                                </li>
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/registros-medicos.html">
                                        <i class="bi bi-clipboard2-pulse me-1"></i>Registros
                                    </a>
                                </li>
                            ` : ''}
                            ${userData?.role === 'admin' ? `
                                <li class="nav-item">
                                    <a class="nav-link" href="/pages/admin.html">
                                        <i class="bi bi-shield-check me-1"></i>Admin
                                    </a>
                                </li>
                            ` : ''}
                            <li class="nav-item dropdown">
                                <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                                    <i class="bi bi-person-circle me-1"></i>${userData?.name || 'Usuario'}
                                </a>
                                <ul class="dropdown-menu dropdown-menu-end">
                                    <li><span class="dropdown-item-text text-muted small">${userData?.role}</span></li>
                                    <li><hr class="dropdown-divider"></li>
                                    <li><a class="dropdown-item" href="#" id="logout-btn">
                                        <i class="bi bi-box-arrow-right me-2"></i>Cerrar Sesión
                                    </a></li>
                                </ul>
                            </li>
                        ` : `
                            <li class="nav-item">
                                <a class="nav-link" href="/pages/login.html">
                                    <i class="bi bi-box-arrow-in-right me-1"></i>Iniciar Sesión
                                </a>
                            </li>
                            <li class="nav-item">
                                <a class="btn btn-light ms-lg-2" href="/pages/register.html">Registrarse</a>
                            </li>
                        `}
                    </ul>
                </div>
            </div>
        </nav>
    `;
    
    
    document.getElementById('navbar-container').innerHTML = navbarHTML;

    const navLinks = document.querySelectorAll('#navbarNav .nav-link');

    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (!href) return;

        const linkUrl = new URL(href, window.location.origin);
        const linkPath = linkUrl.pathname;

        if (currentPath === '/' && (linkPath === '/' || linkPath === '/index.html')) {
            link.classList.add('active');
        } else if (currentPath === linkPath) {
            link.classList.add('active');
        }
    });

    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            logout();
        });
    }
}