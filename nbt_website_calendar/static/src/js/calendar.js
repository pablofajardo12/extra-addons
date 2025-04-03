odoo.define('nbt_website_calendar.s_calendar', function (require) {
    'use strict';

    var ajax = require('web.ajax');
    var core = require('web.core');
    var publicWidget = require('web.public.widget');

    var QWeb = core.qweb;

    const CalendarWidget = publicWidget.Widget.extend({

        selector: '.s_nbt_calendar',
        template: 'snippets_portal_calendar',

        init: function () {
            this._super.apply(this, arguments);
            this.showCalendar = true;
        },

        composeCalendar: function () {
            // ajax.loadJS('https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/index.global.min.js').then(() => {
            var calendarEl = document.getElementById('fcalendar_portal');
             // 1. Determinar ruta y tipo de carga según la URL actual
            const currentPath = window.location.pathname;

            let eventSourceOptions = {
                url: '/nbt_website_calendar/events',
                format: 'json'
            };

            if (currentPath.startsWith('/events')) {
                eventSourceOptions = {
                    url: '/events/data',
                    format: 'json'
                };
            }
            var calendar = new FullCalendar.Calendar(calendarEl, {
                initialView: 'dayGridMonth',
                eventDidMount: function (info) {
                    var tooltip = new Tooltip(info.el, {
                        title: info.event.extendedProps.description,
                        placement: 'top',
                        trigger: 'hover',
                        container: 'body'
                    });
                },
                headerToolbar: {
                    left: 'dayGridMonth,timeGridWeek',
                    center: 'title',
                    right: 'prev,next today',
                },
                events: eventSourceOptions,
                locale: 'es',
                buttonText: {
                    today: 'Hoy',
                    month: 'Mes',
                    week: 'Semana',
                    day: 'Día',
                    list: 'Lista',
                },
                eventBackgroundColor: '#fec21b',
                eventTextColor: '#000000',
                eventBorderColor: '#fec21b',
                eventClick: function (info) {
                    console.log(info.event)
                    Swal.fire({
                        title: info.event.title || 'Evento',
                        html: `
                                <b>Fecha:</b> ${info.event.start.toLocaleDateString()}<br><br>
                                <b>Descripción:</b> ${info.event.extendedProps.description || "Sin descripción"}<br><br>
                                <b>Responsable:</b> ${info.event.extendedProps.responsable || "No asignado"}<br><br>
                                <b>Participantes:</b> ${info.event.extendedProps.participantes || "No especificados"}
                            `,
                        /*icon: 'info',*/
                        confirmButtonText: 'Cerrar'
                    });
                }
            });
            calendar.render();
            this.render();
            // });
        },
        willStart: function () {
            return Promise.all([
                this._super.apply(this, arguments),
                this.composeCalendar()
            ]);
        },
        render: function () {
            var div = document.createElement('div');
            div.id = 'fcalendar_portal';
            this.$el.append(div);
        },
    });

    publicWidget.registry.calendar = CalendarWidget

    return {
        CalendarWidget: CalendarWidget,
    };
});
