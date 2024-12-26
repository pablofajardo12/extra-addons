$(document).ready(function () {
    // Selecciona el elemento sidebar
    const sidebar = document.querySelector('.sidebar');

    // Verifica si el sidebar existe
    if (sidebar) {
        // Al hacer clic en el botón hamburguesa
        $('#hamburger_menu').on('click', function (e) {
            e.preventDefault();
            $(".sidebar").toggleClass("active");
        });

        // Función para manejar el cambio de clase según el tamaño de la pantalla
        function handleResize() {
            if (window.matchMedia('(max-width: 768px)').matches) {
                // Si la pantalla es menor o igual a 768px, quita la clase 'active'
                sidebar.classList.remove('active');
            } else {
                // Si la pantalla es mayor a 768px, siempre muestra el sidebar
                sidebar.classList.add('active');
            }
        }

        // Ejecutar la función al cargar la página
        handleResize();

        // Detectar cambios de tamaño en la ventana
        window.addEventListener('resize', handleResize);

        // Ocultar el sidebar al hacer clic fuera de él solo en pantallas pequeñas
        $(document).on('click', function (e) {
            // Verifica si la pantalla es pequeña y el clic no ocurrió dentro del sidebar o del botón hamburguesa
            if (
                window.matchMedia('(max-width: 768px)').matches &&
                !$(e.target).closest('.sidebar, #hamburger_menu').length
            ) {
                sidebar.classList.remove('active');
            }
        });
    } else {
        console.error('No se encontró el elemento ".sidebar" en el DOM.');
    }
});
