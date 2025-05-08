# -*- coding: utf-8 -*-
from odoo import http, fields
from odoo.http import request, Response
import json
from dateutil import parser
import pytz

class NbtWebsiteCalendar(http.Controller):

    @http.route('/nbt_website_calendar/events', auth='public', type='http', website=True)
    def get_events(self, start, end):
        try:
            # Parsear las fechas utilizando dateutil.parser
            start_datetime = parser.isoparse(start)
            end_datetime = parser.isoparse(end)

            # Convertir las fechas a UTC
            start_utc = start_datetime.astimezone(pytz.UTC)
            end_utc = end_datetime.astimezone(pytz.UTC)

            # Formatear las fechas según el formato de Odoo
            start_date = fields.Datetime.to_string(start_utc)
            end_date = fields.Datetime.to_string(end_utc)

            # Debugging
            print("------------------------------------------------")
            print(f"Start UTC: {start_date}")
            print(f"End UTC: {end_date}")

            # Buscar los eventos en el modelo de eventos de Odoo (calendar.event)
            events = request.env['calendar.event'].sudo().search([
                ('start', '>=', start_date),
                ('stop', '<=', end_date) 
            ])

            # Formatear los eventos para FullCalendar
            events_data = [{
                'title': event.name,
                'start': event.start.strftime("%Y-%m-%dT%H:%M:%S"),  # Formato ISO sin zona horaria
                'end': event.stop.strftime("%Y-%m-%dT%H:%M:%S"),    # Formato ISO sin zona horaria
                'allDay': event.allday,  # Indica si es un evento de todo el día
                'id': event.id,          # ID del evento para futuras modificaciones
                'description': event.description or '',  # Descripción del evento
                'displayEventTime': True,  # Mostrar la hora de inicio del evento
                'displayEventEnd': True,  # Mostrar la hora de finalización del evento
                'responsable': event.user_id.name, #Nombre del responsable
                'participantes': ', '.join(event.partner_ids.mapped('name'))
            } for event in events]

            # Devolver una respuesta JSON con el encabezado adecuado
            return Response(
                json.dumps(events_data),
                mimetype='application/json',
                status=200
            )
        
        except Exception as e:
            # Manejo de errores
            print(f"Error al obtener eventos: {e}")
            return Response(
                json.dumps({'error': str(e)}),
                mimetype='application/json',
                status=400
            )
