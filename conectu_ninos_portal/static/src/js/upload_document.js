$(document).ready(function () {
    // Función para mostrar toast
    function showToast(title, message, category) {
        var $toast = $('<div class="toast" role="alert" aria-live="assertive" aria-atomic="true" data-delay="6000" style="position: absolute; bottom: 20px; right: 40px; width: 450px;">' + //autohide toast after 5 seg
            '  <div class="toast-header bg">' +
            '    <strong class="me-auto">' + title + '</strong>' +
            '     <button type="button" class="ml-2 mb-1 close" data-dismiss="toast" aria-label="Close"><span aria-hidden="true">&times;</span></button>' + //bootstrap 5
            '  </div>' +
            '  <div class="toast-body">' + message + '</div>' +
            '</div>');

        $toast.appendTo(document.body);
        $toast.toast('show'); // Mostrar el toast
    }

    $('.dimension-header').click(function () {
        $(this).next().toggle();
    })

    $('#uploadButton').click(function () {
        console.log('click');
        // seleccionar el input que esta dentro del boton
        $(this).find('input[type="file"]').click();
    });

    // Maneja el cambio de archivo
    // Maneja el cambio de archivo
    $('#uploadButton input[type="file"]').on('change', function (e) {
        var file = e.target.files[0];
        var $uploadButton = $('#uploadButton');

        if (file) {
            const maxSizeInBytes = 10 * 1024 * 1024; // 10MB

            if (file.size > maxSizeInBytes) {
                showToast("Error", "El archivo es demasiado grande. El tamaño máximo permitido es de 10MB.", "danger");
                $(this).val(''); // Limpia el input
                return;
            }
            if (file.type !== 'application/pdf') {
                showToast("Error", "El archivo debe ser un PDF.", "danger");
                $(this).val(''); // Limpia el input
                return;
            }

            // Mostrar loader y nombre del archivo
            var originalContent = $uploadButton.html();
            $uploadButton.html(`
                <div class="text-center">
                    <svg class="animate-spin h-6 w-6 mx-auto text-gray-400" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    <p class="mt-2 text-sm text-gray-600">Subiendo: ${file.name}</p>
                </div>
            `);

            const documentTypeId = $('#documentType').find('option:selected').val();
            console.log('documentTypeId', documentTypeId);

            // Crear FormData y agregar el archivo
            var formData = new FormData();
            formData.append('attachment', file);
            formData.append('linea_id', documentTypeId);

            $.ajax({
                url: '/my/children/upload_document',
                type: 'POST',
                data: formData,
                processData: false,  // Importante para FormData
                contentType: false,  // Importante para FormData
                success: function (data) {
                    console.log(data);
                    var json_response = JSON.parse(data);
                    if (json_response.error) {
                        showToast("Error", json_response.error, "danger");
                    } else if (json_response.error_message) {
                        showToast("Error", json_response.error_message, "danger");
                    } else {
                        showToast("Éxito", "Archivo cargado correctamente", "success");
                        // Actualizar la interfaz para mostrar el archivo cargado
                        $uploadButton.html(`
                            <div class="text-center">
                                <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 mx-auto text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                                </svg>
                                <p class="mt-2 text-sm text-gray-600">${file.name}</p>
                                <p class="text-xs text-gray-500">Archivo cargado</p>
                            </div>
                        `);

                        // Opcional: después de un tiempo, volver al estado original
                        setTimeout(function () {
                            $uploadButton.html(originalContent);
                        }, 3000);
                    }
                },
                error: function (error) {
                    console.error(error);
                    showToast("Error", "Error al cargar el archivo", "danger");
                    $uploadButton.html(originalContent);
                }
            });

        } else {
            // Si se cancela la selección del archivo limpiar el input
            $(this).val('');
        }

        // Limpiar el input
        $(this).val('');
    });
});