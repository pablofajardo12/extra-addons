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

    $('form.document-upload').submit(function (event) {
        event.preventDefault(); // Evitar que el formulario se envíe normalmente
        const $form = $(this);
        const url = $form.attr('action');
        const formData = new FormData($form[0]);
        var $uploadButton = $form.find('button[type="submit"]');
        var $uploadingSpinner = $form.find('.uploading-spinner');

        $uploadButton.prop('disabled', true);
        $uploadingSpinner.removeClass('d-none');

        $.ajax({
            url: url,
            type: 'POST',
            data: formData,
            processData: false,  // Importante para FormData
            contentType: false,  // Importante para FormData
            success: function (data) {
                var json_response = JSON.parse(data);
                if (json_response.error) {
                    showToast("Error", json_response.error, "danger");
                } else if (json_response.error_message) {
                    showToast("Error", json_response.error_message, "danger");
                } else {
                    var attachment_id = json_response.attachment_id;

                    var $downloadLink = $form.closest('tr').find('a.btn-download-file').first(); // Usar .first() o eq(0)
                    // Si no existe el enlace de descarga crearlo en el segundo td, reemplazar el texto que tenia
                    if ($downloadLink.length === 0) {
                        $downloadLink = $('<a class="btn-download-file" href="/web/content/' + attachment_id + '?download=true" target="_blank">Descargar</a>');
                        $form.closest('tr').find('td').eq(1).html($downloadLink);
                    } else {
                        // Actualizar el href del enlace de descarga usando jQuery
                        $downloadLink.attr('href', '/web/content/' + attachment_id + '?download=true');
                    }

                    // Mostrar toast de éxito
                    showToast("Éxito", "Archivo cargado con éxito.", "success");
                    $form.find('.custom-file-label').removeClass("selected").html('Choose file');
                    $form[0].reset();
                }
            },
            error: function (error) {
                // Mostrar toast de error
                showToast("Error", "Error al subir el archivo.", "danger");
            },
            complete: function () { //siempre se ejecuta esta funcion
                $uploadButton.prop('disabled', false);
                $uploadingSpinner.addClass('d-none');
            }
        });
    });

    $('.dimension-header').click(function () {
        $(this).next().toggle();
    })

    $('.file-upload').change(function (e) {
        var file = e.target.files;

        if (file.length > 0) {
            file = file[0];
            // Agregar validación del lado del cliente (tamaño y tipo de archivo)
            const maxSizeInBytes = 10 * 1024 * 1024; // 10MB

            console.log(file);

            if (file.size > maxSizeInBytes) {
                showToast("Error", "El archivo es demasiado grande. El tamaño máximo permitido es de 10MB.", "danger");
                $(this).next('.upload-button').hide();
                return;
            } else if (file.type !== 'application/pdf') {
                showToast("Error", "El archivo debe ser un PDF.", "danger");
                $(this).next('.upload-button').hide();
                return;
            } else {
                $(this).next('.upload-button').show();
            }
        } else {
            $(this).next('.upload-button').hide();
        }
    });
});