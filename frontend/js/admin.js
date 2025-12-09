        import { API_URL, fetchWithAuth, showAlert, isAuthenticated, getUserData } from '../config.js';
        import { renderNavbar } from '../js/navbar.js';

        // Verificar autenticación y rol de administrador
        const userData = getUserData();
        if (!isAuthenticated() || userData.role !== 'admin') {
            window.location.href = '/pages/login.html';
        }

        // Inicializar la barra de navegación
        renderNavbar();

        // Variables globales
        let users = [], pets = [], appointments = [], records = [];
        let chartInstances = {};

        // Función para formatear fechas
        const formatDate = (dateString) => {
            const options = { year: 'numeric', month: 'short', day: 'numeric' };
            return new Date(dateString).toLocaleDateString('es-ES', options);
        };

        // Función para agrupar datos
        const groupBy = (array, key) => {
            return array.reduce((result, item) => {
                const keyValue = typeof key === 'function' ? key(item) : item[key];
                (result[keyValue] = result[keyValue] || []).push(item);
                return result;
            }, {});
        };

        // Función para crear o actualizar gráficos
        function createOrUpdateChart(id, element, config) {
            if (chartInstances[id]) {
                chartInstances[id].destroy();
            }
            chartInstances[id] = new Chart(element, config);
        }

        // Función para cargar todos los datos del dashboard
        async function cargarDashboard() {
            try {
                // Mostrar loading
                document.getElementById('usuarios-tbody').innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center py-4">
                            <div class="spinner-border text-primary" role="status">
                                <span class="visually-hidden">Cargando...</span>
                            </div>
                        </td>
                    </tr>`;

                // Cargar datos en paralelo
                const [usersRes, petsRes, appointmentsRes, recordsRes] = await Promise.all([
                    fetchWithAuth(`${API_URL}/api/users`),
                    fetchWithAuth(`${API_URL}/api/pets`),
                    fetchWithAuth(`${API_URL}/api/appointments`),
                    fetchWithAuth(`${API_URL}/api/medical-records`)
                ]);

                users = await usersRes.json();
                pets = await petsRes.json();
                appointments = await appointmentsRes.json();
                records = await recordsRes.json();

                // Actualizar KPIs
                document.getElementById('total-usuarios').textContent = users.length;
                document.getElementById('total-mascotas').textContent = pets.length;
                document.getElementById('total-citas').textContent = appointments.length;
                document.getElementById('total-registros').textContent = records.length;

                // Renderizar gráficos
                renderCharts(users, pets, appointments, records);
                
                // Renderizar lista de usuarios
                renderUsuarios(users);

            } catch (error) {
                console.error('Error cargando datos:', error);
                showAlert('Error al cargar los datos del dashboard', 'danger');
            }
        }

        // Función para renderizar la tabla de usuarios
        function renderUsuarios(usuarios) {
            const tbody = document.getElementById('usuarios-tbody');
            
            if (!usuarios.length) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center py-4">No hay usuarios registrados</td>
                    </tr>`;
                return;
            }

            document.getElementById('usuarios-count-label').textContent = `${usuarios.length} usuario${usuarios.length !== 1 ? 's' : ''}`;

            tbody.innerHTML = usuarios.map(usuario => `
                <tr>
                    <td>
                        <div class="d-flex align-items-center">
                            <div class="user-avatar me-2">
                                ${usuario.name.charAt(0).toUpperCase()}
                            </div>
                            <div>
                                <div class="fw-bold">${usuario.name}</div>
                                <small class="text-muted">ID: ${usuario.id}</small>
                            </div>
                        </div>
                    </td>
                    <td>${usuario.email}</td>
                    <td>
                        <span class="badge ${usuario.role === 'admin' ? 'bg-danger' : 'bg-primary'}">
                            ${usuario.role === 'admin' ? 'Administrador' : usuario.role === 'veterinarian' ? 'Veterinario' : 'Dueño'}
                        </span>
                    </td>
                    <td>
                        <span class="badge ${usuario.verified ? 'bg-success' : 'bg-warning text-dark'}">
                            ${usuario.verified ? 'Verificado' : 'Pendiente'}
                        </span>
                    </td>
                    <td>${formatDate(usuario.created_at)}</td>
                    <td>
                        <div class="btn-group btn-group-sm">
                            <button class="btn btn-outline-primary btn-sm" title="Editar">
                                <i class="bi bi-pencil"></i>
                            </button>
                            ${userData.id !== usuario.id ? `
                                <button class="btn btn-outline-danger btn-sm" 
                                        onclick="window.eliminarUsuario(${usuario.id})" 
                                        title="Eliminar">
                                    <i class="bi bi-trash"></i>
                                </button>
                            ` : ''}
                        </div>
                    </td>
                </tr>
            `).join('');
        }

        // Función para renderizar todos los gráficos
        function renderCharts(users, pets, appointments, records) {
            // 1. Gráfico de usuarios por rol
            const usersByRole = groupBy(users, u => u.role);
            const roles = Object.keys(usersByRole).map(role => 
                role === 'admin' ? 'Administradores' : 
                role === 'veterinarian' ? 'Veterinarios' : 'Dueños'
            );
            const rolesCount = Object.values(usersByRole).map(arr => arr.length);
            
            createOrUpdateChart('usersByRole', document.getElementById('chart-users-by-role'), {
                type: 'doughnut',
                data: {
                    labels: roles,
                    datasets: [{
                        data: rolesCount,
                        backgroundColor: ['#dc3545', '#0d6efd', '#198754', '#ffc107', '#6f42c1'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom' }
                    }
                }
            });

            // 2. Gráfico de usuarios verificados vs no verificados
            const verifiedCount = users.filter(u => u.verified).length;
            const notVerifiedCount = users.length - verifiedCount;
            
            createOrUpdateChart('usersVerified', document.getElementById('chart-users-verified'), {
                type: 'pie',
                data: {
                    labels: ['Verificados', 'No verificados'],
                    datasets: [{
                        data: [verifiedCount, notVerifiedCount],
                        backgroundColor: ['#198754', '#ffc107'],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom' }
                    }
                }
            });

            // 3. Gráfico de mascotas por especie
            const petsBySpecies = groupBy(pets, p => p.species || 'Sin especificar');
            const species = Object.keys(petsBySpecies);
            const speciesCount = Object.values(petsBySpecies).map(arr => arr.length);
            
            createOrUpdateChart('petsBySpecies', document.getElementById('chart-pets-by-species'), {
                type: 'bar',
                data: {
                    labels: species,
                    datasets: [{
                        label: 'Mascotas',
                        data: speciesCount,
                        backgroundColor: '#0d6efd',
                        borderWidth: 0,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true,
                            ticks: { stepSize: 1 }
                        }
                    }
                }
            });

            // 4. Gráfico de citas por estado
            const appointmentsByStatus = groupBy(appointments, a => a.status || 'pendiente');
            const statuses = Object.keys(appointmentsByStatus).map(status => 
                status === 'scheduled' ? 'Programada' : 
                status === 'in_progress' ? 'En progreso' :
                status === 'completed' ? 'Completada' : 
                status === 'cancelled' ? 'Cancelada' : 'Pendiente'
            );
            const statusCount = Object.values(appointmentsByStatus).map(arr => arr.length);
            
            createOrUpdateChart('appointmentsByStatus', document.getElementById('chart-appointments-by-status'), {
                type: 'bar',
                data: {
                    labels: statuses,
                    datasets: [{
                        label: 'Citas',
                        data: statusCount,
                        backgroundColor: ['#6f42c1', '#0dcaf0', '#198754', '#dc3545', '#ffc107'],
                        borderWidth: 0,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true,
                            ticks: { stepSize: 1 }
                        }
                    }
                }
            });

            // 5. Gráfico de citas por día (últimos 14 días)
            const last14Days = Array.from({ length: 14 }, (_, i) => {
                const d = new Date();
                d.setDate(d.getDate() - (13 - i));
                return d.toISOString().split('T')[0];
            });

            const appointmentsByDay = last14Days.map(date => {
                return appointments.filter(a => a.date === date).length;
            });

            createOrUpdateChart('appointmentsByDay', document.getElementById('chart-appointments-by-day'), {
                type: 'line',
                data: {
                    labels: last14Days.map(date => {
                        const d = new Date(date);
                        return d.toLocaleDateString('es-ES', { day: '2-digit', month: 'short' });
                    }),
                    datasets: [{
                        label: 'Citas por día',
                        data: appointmentsByDay,
                        borderColor: '#0d6efd',
                        backgroundColor: 'rgba(13, 110, 253, 0.1)',
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true,
                            ticks: { stepSize: 1 }
                        }
                    }
                }
            });

            // 6. Gráfico de registros por mes (últimos 6 meses)
            const last6Months = Array.from({ length: 6 }, (_, i) => {
                const d = new Date();
                d.setMonth(d.getMonth() - (5 - i));
                return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
            });

            const recordsByMonth = last6Months.map(month => {
                return records.filter(r => r.created_at.startsWith(month)).length;
            });

            createOrUpdateChart('recordsByMonth', document.getElementById('chart-records-by-month'), {
                type: 'bar',
                data: {
                    labels: last6Months.map(month => {
                        const [year, m] = month.split('-');
                        const monthNames = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'];
                        return `${monthNames[parseInt(m) - 1]} ${year}`;
                    }),
                    datasets: [{
                        label: 'Registros',
                        data: recordsByMonth,
                        backgroundColor: '#198754',
                        borderWidth: 0,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: { 
                            beginAtZero: true,
                            ticks: { stepSize: 1 }
                        }
                    }
                }
            });
        }

        // Función para eliminar usuario
        window.eliminarUsuario = async function(id) {
            if (!confirm('¿Estás seguro de eliminar este usuario? Esta acción no se puede deshacer.')) {
                return;
            }

            try {
                const response = await fetchWithAuth(`${API_URL}/api/users/${id}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    showAlert('Usuario eliminado correctamente', 'success');
                    cargarDashboard(); // Recargar datos
                } else {
                    const data = await response.json();
                    showAlert(data.detail || 'Error al eliminar el usuario', 'danger');
                }
            } catch (error) {
                console.error('Error eliminando usuario:', error);
                showAlert('Error de conexión al eliminar el usuario', 'danger');
            }
        };

        // Función para descargar reporte PDF
        async function descargarReportePDF() {
            try {
                const response = await fetchWithAuth(`${API_URL}/api/admin/report.pdf`);
                
                if (!response.ok) {
                    throw new Error('Error al generar el reporte');
                }

                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `reporte_admin_${new Date().toISOString().split('T')[0]}.pdf`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
                
            } catch (error) {
                console.error('Error descargando reporte:', error);
                showAlert('Error al descargar el reporte', 'danger');
            }
        }

        // Inicialización
        document.addEventListener('DOMContentLoaded', () => {
            // Cargar datos del dashboard
            cargarDashboard();

            // Configurar botón de descarga de reporte
            document.getElementById('btn-descargar-reporte').addEventListener('click', descargarReportePDF);
            document.getElementById('btn-descargar-reporte-2').addEventListener('click', descargarReportePDF);
        });