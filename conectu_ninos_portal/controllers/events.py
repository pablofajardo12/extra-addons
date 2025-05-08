from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
import json


class EventsController(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if 'events_count' in counters:
            values['events_count'] = request.env['calendar.event'].sudo().search_count([])
        
        return values

    @http.route(['/events', '/my/events/page/<int:page>'], type='http', auth="user", website=True)
    def portal_evennts(self, page=1, **kw):
        values = self._prepare_portal_layout_values()

        pager = portal_pager(
            url="/events",
            url_args={},
            total=1,
            page=page,
            step=self._items_per_page
        )

        values.update({
            'events': [],
            'page_name': 'events',
            'pager': pager,
            'default_url': '/events',
            'searchbar_sortings': {},
            'sortby': {},
            'searchbar_filters': {},
            'filterby': {},
            'searchbar_inputs': {},
            'search_in': [],
            'search': {},
        })
        return request.render("conectu_ninos_portal.portal_events", values)
    
    
    @http.route('/events/data', type='http', auth='user')
    def portal_calendar_data(self):
        user = request.env.user
        partner = user.partner_id

        # 1. Obtener los niños del usuario portal
        children = request.env['conectu_ninos.children'].sudo().search([
            '|',
            ('familiar1', '=', partner.id),
            ('familiar2', '=', partner.id)
        ])
        
        # 2. Obtener los maestros asignados a esos niños
        teachers = children.mapped('maestro1')
        teacher_user_ids = teachers.mapped('user_id').ids

        # 3. Buscar eventos creados por esos maestros
        events = request.env['calendar.event'].sudo().search([
            ('user_id', 'in', teacher_user_ids)
        ])

        
        # for e in events:
        #     print(f"--- [{e.id}] {e.name} | {e.start} → {e.stop} | Responsable: {e.user_id.name if e.user_id else 'N/A'}")
        # 4. Formatear los eventos para FullCalendar
        result = []
        for event in events:
            result.append({
                'title': event.name,
                'start': event.start.isoformat() if event.start else None,
                'end': event.stop.isoformat() if event.stop else None,
                'description': event.description or '',
                'responsable': event.user_id.name,
                'participantes': ', '.join(event.partner_ids.mapped('name')),
            })

        #print('---------',json.dumps(result, indent=2, default=str))
        return json.dumps(result, indent=2, default=str)