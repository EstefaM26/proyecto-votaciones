function RegistroInformacion() {
  window.location.href = '/candidato/registro_informacion/actualizar_perfil/';




}

function goBack() {
    // Redirige siempre al dashboard sin abrir modales
    window.location.href = '/candidato/';  // O la URL exacta de tu panel de candidato
}

function quickAction(action) {
    if (action === 'profile') {
      window.location.href = "{% url 'appCandidato:actualizar_perfil' %}";
    }
  }


function RegistroPropuesta() {
    const formHtml = document.getElementById('form_propuesta').innerHTML;

    Swal.fire({
        title: 'Completa todos los campos',
        html: formHtml,
        showCancelButton: true,
        focusConfirm: false,
        confirmButtonText: 'Guardar',
        cancelButtonText: 'Cancelar',
        preConfirm: () => {
            const form = Swal.getPopup().querySelector("#form_propuesta"); 
            const formData = new FormData(form);

            return fetch("", {
                method: "POST",
                body: formData,
                headers: {
                    'X-CSRFToken': formData.get('csrfmiddlewaretoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (!data.success) throw new Error(JSON.stringify(data.mensaje));
            })
            .then(() => {
                Swal.fire("Guardado", "Datos actualizados.", "success")
                .then(() => location.reload());
            })
            .catch(error => {
                Swal.fire("Error", error.message, "error");
            });
        }
    })
}


  


