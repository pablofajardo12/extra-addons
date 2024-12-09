odoo.define('conectu_ninos_portal.asistencia', function (require) {
    'use strict';

    var publicWidget = require('web.public.widget');
    publicWidget.registry.jsTemplate = publicWidget.Widget.extend({
        selector: '.js_calendar',
        composeCalendar() {
            var todayDate = moment().startOf('day');
            var YM = todayDate.format('YYYY-MM');
            var YESTERDAY = todayDate.clone().subtract(1, 'day').format('YYYY-MM-DD');
            var TODAY = todayDate.format('YYYY-MM-DD');
            var TOMORROW = todayDate.clone().add(1, 'day').format('YYYY-MM-DD');
            const child_id = parseInt(window.location.pathname.split('/')[3]);
            return this._rpc({
                'model': 'conectu_ninos.children',
                'method': 'get_asistencias',
                'args': [[child_id]]
            }).then(result => {
                console.log(result)
                var calendar = new FullCalendar.Calendar(document.getElementById('calendar'), {
                    events: result,
                    initialView: 'dayGridMonth',
                    initialEvents: [],
                    height: 800,
                    aspectRatio: 1,
                    contentHeight: "auto",
                    now: TODAY + 'T09:25:00',
                    showNonCurrentDates: false,
                    fixedWeekCount: false,
                    windowResizeDelay: 500,
                    expandRows: true,
                    locale: 'es',
                    buttonText: {
                        today: 'Hoy'  // Cambia el texto del botón "Today" a "HOY"
                    }
                });
                
                setTimeout(() => {
                    calendar.updateSize();
                    calendar.render();
                }, 1000);
                
                const historialTab = document.getElementById('historial-tab');
                historialTab.addEventListener('click', function () {
                    setTimeout(() => {
                        calendar.updateSize();
                        calendar.render();
                    }, 500);
                    
                });
                
            })
        },

        willStart() {
            return Promise.all([
                    this._super.apply(this, arguments),
                    this.composeCalendar()
            ]);
        }
        
    })
})

