from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError, MissingError
from collections import OrderedDict


class CustomerPortalExtended(CustomerPortal):

    def _messages_domain(self):
        """
        Devuelve un dominio que filtra los mensajes de los niños a cargo del usuario.
        """
        children_domain = [
            '|', 
            '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of', [request.env.user.partner_id.id]),
        ]

        children = request.env['conectu_ninos.children'].sudo().search(children_domain)

        return [
            '|',
            '&',
            ('model', '=', 'conectu_ninos.children'),
            ('res_id', 'in', children.ids),
            ('is_children_mass_mailing', '=', True)
        ]

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if 'messages_count' in counters:
            values['messages_count'] = request.env['mail.message'].sudo(
            ).search_count(self._messages_domain())
        return values

    @http.route(['/my/messages', '/my/messages/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_messages(self, page=1, sortby=None, filterby=None, search=None, search_in='record_name', **kw):
        values = self._prepare_portal_layout_values()
        Messages = request.env['mail.message']

        searchbar_sortings = {
            'date': {'label': _('Date'), 'order': 'date desc'},
            'subject': {'label': _('Subject'), 'order': 'subject'},
            # 'record_name': {'label': _('Related Record'), 'order': 'record_name'}
        }

        searchbar_filters = {
            'all': {'label': _('All'), 'domain': []},
        }

        # Define el orden predeterminado
        if not sortby:
            sortby = 'date'
        order = searchbar_sortings[sortby]['order']

        # Define el filtro predeterminado
        if not filterby:
            filterby = 'all'

        domain = self._messages_domain()

        messages_count = Messages.sudo().search_count(domain)

        pager = portal_pager(
            url="/my/messages",
            url_args={'sortby': sortby, 'filterby': filterby,
                      'search': search, 'search_in': search_in},
            total=messages_count,
            page=page,
            step=self._items_per_page
        )

        messages = Messages.sudo().search(
            domain,
            offset=pager['offset'],
            limit=self._items_per_page,
            order=order
        )

        request.session['my_messages_history'] = messages.ids[:100]

        values.update({
            'messages': messages,
            'page_name': 'messages',
            'pager': pager,
            'default_url': '/my/messages',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
            'searchbar_filters': OrderedDict(sorted(searchbar_filters.items())),
            'filterby': filterby,
            'searchbar_inputs': {},
            'search_in': search_in,
            'search': search,
        })
        return request.render("conectu_ninos_mass_mailing.portal_my_messages", values)

    def _messages_get_page_view_values(self, message, access_token, **kwargs):
        values = {
            'page_name': 'message',
            'message': message,
        }

        return self._get_page_view_values(message, access_token, values, 'my_messages_history', False, **kwargs)

    @http.route(['/my/messages/<int:message_id>'], type='http', auth="user", website=True)
    def portal_my_message_details(self, message_id=None, access_token=None, **kw):

        # Obtener el dominio de maestros permitidos
        domain = self._messages_domain()
        domain += [('id', '=', message_id)]

        # Buscar el maestro con sudo() y aplicar el dominio
        message = request.env['mail.message'].sudo().search(domain, limit=1)

        if not message:
            # Si el maestro no está en el dominio permitido, redirigir o mostrar error
            return request.redirect('/my')

        # Preparar los valores para la vista
        values = self._messages_get_page_view_values(
            message, access_token, **kw)

        return request.render("conectu_ninos_mass_mailing.portal_my_message_details", values)
