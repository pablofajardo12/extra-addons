odoo.define('conectu_ninos_portal.invoices', function(require) {
    "use strict";

    var publicWidget = require('web.public.widget');
    "var core = require('web.core'); var session = require('web.session');"

    publicWidget.registry.portalInvoices = publicWidget.Widget.extend({
        selector: '.o_portal_invoices',
        events: {
            
        },

        start: function () {
            this._super.apply(this, arguments);
            if (window.location.pathname === '/my/invoices') {
                // Solo inicializar el widget si estamos en la ruta '/my/invoices'
                this._initializeTarifaButtons();
            }
        },

        // Función que inicializa los botones de tarifa
        _initializeTarifaButtons: function() {
            $('.toggle-tarifa-anual').click(function (e) {
                var $tarifaAnualTable = $(e.currentTarget).closest('.card-body').find('.tarifa-anual');
                $tarifaAnualTable.toggle(); // Muestra u oculta la tabla de tarifas anuales
            });
        
            $('.toggle-tarifa-mensual').click(function(e) {
                var $tarifaMensualTable = $(e.currentTarget).closest('.card-body').find('.tarifa-mensual');
                $tarifaMensualTable.toggle();
            });  

            // Muestra u oculta los detalles de pago de cada tarifa
            $('.toggle-detalles-pagado').click(function(e) {
                var $detallesPagado = $(e.currentTarget).siblings('.detalles-pagado');
                $detallesPagado.toggle();
            });
        },


        // Manejador de eventos para mostrar/ocultar tarifas anuales
        _onToggleTarifaAnual: function (ev) {
            
        },

        // Manejador de eventos para mostrar/ocultar tarifas mensuales
        _onToggleTarifaMensual: function (ev) {
             // Muestra u oculta la tabla de tarifas mensuales
        },


    });
});
