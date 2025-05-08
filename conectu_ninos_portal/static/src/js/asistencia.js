odoo.define('conectu_ninos_portal.asistencia', function (require) {
    'use strict';

    var publicWidget = require('web.public.widget');
    publicWidget.registry.jsTemplate = publicWidget.Widget.extend({
        selector: '.js_calendar',
        
        start() {
            var self = this;
            return this._super.apply(this, arguments).then(function() {
                return self.composeCalendar();
            });
        },
        
        composeCalendar() {
            var self = this;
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
                // Create calendar after data is fetched
                self.calendar = new FullCalendar.Calendar(document.getElementById('calendar'), {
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
                        today: 'Hoy'
                    }
                });
                
                // Render the calendar
                setTimeout(() => {
                    self.calendar.updateSize();
                    self.calendar.render();
                }, 500);
                
                const historialTab = document.getElementById('historial-tab');
                historialTab.addEventListener('click', function () {
                    setTimeout(() => {
                        self.calendar.updateSize();
                        self.calendar.render();
                    }, 500);
                });
                
                return self.calendar;
            });
        },
        
    });
});