// Variables globales
window.fechaInicioSeleccionada ??= null;
window.fechaFinSeleccionada ??= null;
window.flatpickrInstance ??= null;


// Función para mostrar el modal
function mostrarModalFechas() {
    // Clonar el template
    const modalTemplate = document.getElementById('modal-fechas-template');
    const modal = modalTemplate.content.cloneNode(true);
    
    // Añadir al final del body
    const modalContainer = document.createElement('div');
    modalContainer.id = 'modal-fechas-container';
    modalContainer.innerHTML = ''; // Limpiar contenido previo
    modalContainer.appendChild(modal);
    document.body.appendChild(modalContainer);

    // Inicializar flatpickr
    flatpickrInstance = flatpickr("#rango-fechas", {
        mode: "range",
        dateFormat: "Y-m-d",
        locale: "es",
        minDate: "today",
        showMonths: 1,
        static: true,
        onChange: function(selectedDates) {
            if (selectedDates.length === 2) {
                fechaInicioSeleccionada = selectedDates[0];
                fechaFinSeleccionada = selectedDates[1];
            }
        }
    });

    // Manejar el envío del formulario
    const form = modalContainer.querySelector('#form-fechas-votacion');
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        guardarFechas();
    });
}

// Función para guardar las fechas
function guardarFechas() {
    if (!fechaInicioSeleccionada || !fechaFinSeleccionada) {
        Swal.fire({
            icon: 'warning',
            title: 'Selección incompleta',
            text: 'Por favor, selecciona un rango de fechas válido.',
            confirmButtonColor: '#10B981',
        });
        return;
    }

    // Formatear fechas para enviar al servidor
    const formData = new FormData();
    formData.append('form_type', 'fecha');
    formData.append('fecha_inicio', fechaInicioSeleccionada.toISOString().split('T')[0]);
    formData.append('fecha_fin', fechaFinSeleccionada.toISOString().split('T')[0]);

    // Mostrar carga
    Swal.fire({
        title: 'Guardando...',
        allowOutsideClick: false,
        didOpen: () => {
            Swal.showLoading();
        }
    });

    // Enviar datos al servidor
    fetch('', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            Swal.fire({
                icon: 'success',
                title: '¡Guardado!',
                text: 'Las fechas se han configurado correctamente.',
                confirmButtonColor: '#10B981',
            }).then(() => {
                location.reload();
            });
        } else {
            throw new Error(data.error || 'Error al guardar las fechas');
        }
    })
    .catch(error => {
        Swal.fire({
            icon: 'error',
            title: 'Error',
            text: error.message || 'Ocurrió un error al guardar las fechas',
            confirmButtonColor: '#EF4444',
        });
    })
    .finally(() => {
        cerrarModal();
    });
}

// Función para cerrar el modal
function cerrarModal() {
    const modal = document.getElementById('modal-fechas-container');
    if (modal) {
        modal.remove();
    }
    if (flatpickrInstance) {
        flatpickrInstance.destroy();
        flatpickrInstance = null;
    }
}

// Cerrar al hacer clic fuera del modal
document.addEventListener('click', function(e) {
    const modalContainer = document.getElementById('modal-fechas-container');
    if (modalContainer && e.target === modalContainer) {
        cerrarModal();
    }
});


// aqui Cierra lo del modal


// function fechaVotacion() {
//     const formHtml = document.getElementById("form-fecha-votacion-template").innerHTML;

//     Swal.fire({
//         title: 'Configurar Fecha de Votación',
//         html: formHtml,
//         showCancelButton: true,
//         confirmButtonText: 'Guardar',
//         cancelButtonText: 'Cancelar',
//         didOpen: () => {
//             document.querySelectorAll("#form-fecha-swal input").forEach(input => {
//                 input.classList.add(
//                     "border","border-gray-300","rounded","px-3","py-2","w-full","mt-1"
//                 );
//             });
//         },
//         preConfirm: () => {
//             const form = document.getElementById("form-fecha-swal");
//             const formData = new FormData(form);

//             return fetch("", {
//                 method: "POST",
//                 body: formData,
//                 headers: {
//                     'X-CSRFToken': formData.get('csrfmiddlewaretoken')
//                 }
//             }).then(response => response.json())
//             .then(data => {
//                 if (!data.success) throw new Error(data.error || "Error al guardar");
//             }).then(() => {
//                 Swal.fire("Guardado", "La fecha fue configurada.", "success")
//                     .then(() => location.reload());
//             }).catch(error => {
//                 Swal.fire("Error", error.message, "error");
//             });
//         }
//     });
// }

function nuevoVotante() {
    console.log('Abriendo modal de nuevo votante');

    const formHtml = document.getElementById("form-nuevo-votante-template").innerHTML;

    Swal.fire({
        title: 'Nuevo Votante',
        html: formHtml,
        showCancelButton: true,
        focusConfirm: false,
        confirmButtonText: 'Guardar',
        cancelButtonText: 'Cancelar',

        preConfirm: () => {
            const form = Swal.getPopup().querySelector("#form-nuevo-votante-swal");
            const formData = new FormData(form);

            // 👇 Limpiar errores anteriores
            form.querySelectorAll(".form-error").forEach(el => el.remove());

            return fetch("/gestor/gestor/", {
                method: "POST",
                body: formData,
                headers: {
                    'X-CSRFToken': formData.get('csrfmiddlewaretoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                console.log("Respuesta del backend:", data);

                if (!data.success) {
                    if (data.errors) {
                        for (let campo in data.errors) {
                            const mensaje = data.errors[campo][0];
                            const input = form.querySelector(`[name="${campo}"]`);
                            if (input) {
                                const errorDiv = document.createElement('div');
                                errorDiv.className = 'form-error text-red-500 text-sm mt-1';
                                errorDiv.textContent = mensaje;
                                input.insertAdjacentElement('afterend', errorDiv);
                            }
                        }
                        return false; // No cerrar el modal
                    } else {
                        Swal.showValidationMessage(data.error || "Error al guardar");
                        return false;
                    }
                }

                return data;
            })
            .catch(error => {
                console.error("Error completo:", error);
                Swal.showValidationMessage(`Error en la petición: ${error.message}. Revisa la consola para más detalles.`);
            });
        }
    }).then((result) => {
        if (result.isConfirmed) {
            Swal.fire("Guardado", "El votante ha sido añadido.", "success")
                .then(() => location.reload());
        }
    });
}


function enviarMensajeMasivo() {
    document.getElementById("btnEnviarMensaje").addEventListener("click", function () {
        const url = this.dataset.url;

        Swal.fire({
            title: 'Escribe el mensaje a enviar',
            input: 'textarea',
            inputPlaceholder: 'Escribe tu mensaje aquí...',
            showCancelButton: true,
            confirmButtonText: 'Enviar',
            cancelButtonText: 'Cancelar',
            customClass: {
                popup: 'bg-white dark:bg-gray-800 rounded-xl shadow-2xl',
                title: 'text-2xl font-bold text-gray-800 dark:text-white',
                htmlContainer: 'text-gray-600 dark:text-gray-300',
                confirmButton: 'bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-6 rounded-lg transition-colors',
                cancelButton: 'bg-gray-200 hover:bg-gray-300 text-gray-800 font-medium py-2 px-6 rounded-lg transition-colors ml-2',
                input: 'mt-4 p-2 w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent'
            },
            preConfirm: (mensaje) => {
                if (!mensaje) {
                    Swal.showValidationMessage('Debes escribir un mensaje');
                }
                return mensaje;
            }
        }).then((result) => {
            if (result.isConfirmed) {
                // Mostrar mensaje de espera
                Swal.fire({
                    title: 'Enviando mensajes...',
                    html: 'Por favor espera mientras se envían los correos',
                    allowOutsideClick: false,
                    customClass: {
                        popup: 'bg-white dark:bg-gray-800 rounded-xl shadow-2xl',
                        title: 'text-2xl font-bold text-gray-800 dark:text-white',
                        htmlContainer: 'text-gray-600 dark:text-gray-300'
                    },
                    didOpen: () => {
                        Swal.showLoading();
                    }
                });

                fetch(url, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').getAttribute('content'),
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ mensaje: result.value })
                })
                .then(response => {
                    if (!response.ok) throw new Error("Error al enviar");
                    return response.json();
                })
                .then(data => {
                    Swal.close(); // Cierra "enviando"

                    if (data.ok) {
                        // Mostrar resultado exitoso
                        Swal.fire({
                            title: '¡Éxito!',
                            html: `Mensajes enviados correctamente<br><br>
                                  <strong>Total:</strong> ${data.total}<br>
                                  <strong>Enviados:</strong> ${data.enviados}<br>
                                  <strong>Fallidos:</strong> ${data.fallidos}`,
                            icon: 'success',
                            customClass: {
                                popup: 'bg-white dark:bg-gray-800 rounded-xl shadow-2xl',
                                title: 'text-2xl font-bold text-gray-800 dark:text-white',
                                htmlContainer: 'text-gray-600 dark:text-gray-300',
                                confirmButton: 'bg-emerald-600 hover:bg-emerald-700 text-white font-medium py-2 px-6 rounded-lg transition-colors'
                            }
                        });
                    }
                })
                .catch(error => {
                    Swal.fire({
                        title: 'Error',
                        text: 'Ocurrió un error al enviar los mensajes: ' + error.message,
                        icon: 'error',
                        customClass: {
                            popup: 'bg-white dark:bg-gray-800 rounded-xl shadow-2xl',
                            title: 'text-2xl font-bold text-gray-800 dark:text-white',
                            htmlContainer: 'text-gray-600 dark:text-gray-300',
                            confirmButton: 'bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-6 rounded-lg transition-colors'
                        }
                    });
                });
            }
        });
    });
}
document.addEventListener("DOMContentLoaded", function () {
    enviarMensajeMasivo();
});



