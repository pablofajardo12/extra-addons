$(document).ready(function() {
    $('form.document-upload').each(function() { //Iterate over each form
        var $form = $(this);
        var $fileInput = $form.find('input[type="file"]');
        var $submitButton = $form.find('button[type="submit"]');

        $submitButton.hide(); // Hide the submit button initially

        $fileInput.change(function() {
            if ($fileInput.val()) {
                $submitButton.addClass('active');
            } else {
                $submitButton.removeClass('active');
            }
        });
    });

    $('.dimension-header').click(function() {
        $(this).next().toggle();
    })
});