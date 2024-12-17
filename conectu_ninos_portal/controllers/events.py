from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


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