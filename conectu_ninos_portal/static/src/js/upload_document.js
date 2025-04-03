$(document).ready(function () {
    function showToast(title, message, category) {
        var $toast = $('<div class="toast" role="alert" aria-live="assertive" aria-atomic="true" data-delay="6000" style="position: absolute; bottom: 20px; right: 40px; width: 450px;">' +
            '  <div class="toast-header bg">' +
            '    <strong class="me-auto">' + title + '</strong>' +
            '     <button type="button" class="ml-2 mb-1 close" data-dismiss="toast" aria-label="Close"><span aria-hidden="true">&times;</span></button>' +
            '  </div>' +
            '  <div class="toast-body">' + message + '</div>' +
            '</div>');

        $toast.appendTo(document.body);
        $toast.toast('show');
    }

    $('.dimension-header').click(function () {
        $(this).next().toggle();
    });

    // Almacenar el contenido original del botón
    var originalUploadContent = $('#uploadButton').html();

    $('#uploadButton').click(function () {
        console.log('click');
        $(this).find('input[type="file"]').click();
    });

    $('#uploadButton input[type="file"]').on('change', function (e) {
        console.log('change');
        var file = e.target.files[0];
        var $uploadButton = $('#uploadButton');
        var $fileInput = $(this);

        if (file) {
            const maxSizeInBytes = 10 * 1024 * 1024;

            if (file.size > maxSizeInBytes) {
                showToast("Error", "El archivo es demasiado grande. El tamaño máximo permitido es de 10MB.", "danger");
                $fileInput.val('');
                return;
            }
            console.log(file.type)
            const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg'];
            if (!allowedTypes.includes(file.type)) {
                showToast("Error", "El archivo debe ser un PDF o una imagen.", "danger");
                $fileInput.val('');
                return;
            }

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

            var formData = new FormData();
            formData.append('attachment', file);
            formData.append('linea_id', documentTypeId);

            $.ajax({
                url: '/my/children/upload_document',
                type: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                success: function (data) {
                    console.log(data);
                    var json_response = JSON.parse(data);
                    if (json_response.error || json_response.error_message) {
                        showToast("Error", json_response.error || json_response.error_message, "danger");
                        $uploadButton.html(originalUploadContent);
                    } else {
                        showToast("Éxito", "Archivo cargado correctamente", "success");

                        // Mostrar mensaje de éxito brevemente
                        $uploadButton.html(`
                            <div class="text-center">
                                <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 mx-auto text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                                </svg>
                                <p class="mt-2 text-sm text-gray-600">${file.name}</p>
                                <p class="text-xs text-gray-500">Archivo cargado</p>
                            </div>
                        `);

                        // Esperar un momento y luego recargar la página
                        setTimeout(function () {
                            window.location.reload();
                        }, 1000);
                    }
                },
                error: function (error) {
                    console.error(error);
                    showToast("Error", "Error al cargar el archivo", "danger");
                    $uploadButton.html(originalUploadContent);
                },
                complete: function () {
                    // Limpiar el input file para permitir cargar el mismo archivo nuevamente
                    $fileInput.val('');
                }
            });
        }
    });
});