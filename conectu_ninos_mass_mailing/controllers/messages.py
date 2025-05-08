from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError, MissingError
from collections import OrderedDict
from odoo.osv import expression
import json
import logging
import base64

_logger = logging.getLogger(__name__)

class CustomerPortalExtended(CustomerPortal):
    
    def _get_children_groups(self):
        """
        Devuelve los grupos de los niños a cargo del usuario.
        """
        children_domain = [
            '|',
            '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of', [request.env.user.partner_id.id]),
        ]

        children = request.env['conectu_ninos.children'].sudo().search(children_domain)
        return children.mapped('grupo_id')

    def _get_children_centros(self):
        """
        Devuelve los centros de los niños a cargo del usuario.
        """
        children_domain = [
            '|',
            '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of', [request.env.user.partner_id.id]),
        ]

        children = request.env['conectu_ninos.children'].sudo().search(children_domain)
        return children.mapped('school_id')

    def _messages_domain(self):
        """
        Devuelve un dominio que filtra los mensajes de los niños a cargo del usuario
        y los mensajes masivos destinados a sus grupos o centros.
        """
        # Obtener los grupos y centros de los hijos
        user_children_groups = self._get_children_groups()
        user_children_centros = self._get_children_centros()
        
        # Obtener los mensajes masivos que corresponden a los grupos o centros
        massive_messages = request.env['children.massive.message'].sudo().search([
            '|',
            ('grupos', 'in', user_children_groups.ids),
            ('centros', 'in', user_children_centros.ids)
        ])

        # Obtener los niños del usuario
        children_domain = [
            '|',
            '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of', [request.env.user.partner_id.id]),
        ]
        children = request.env['conectu_ninos.children'].sudo().search(children_domain)

        return [
            '&',  # Todos los mensajes que no sean internos
            ('is_internal', '=', False),
            '|',  # O son mensajes de los niños O son mensajes masivos relevantes
            '&',  # Mensajes directos de los niños
            ('model', '=', 'conectu_ninos.children'),
            ('res_id', 'in', children.ids),
            '&',  # Mensajes masivos para grupos/centros relevantes
            ('model', '=', 'children.massive.message'),
            ('res_id', 'in', massive_messages.ids)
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

    @http.route(['/my/messages'], type='json', auth="public", methods=['POST'], website=True)
    def get_messages(self, inbox=None, **kw):
        domain = self._messages_domain()

        if inbox == 'inbox' or not inbox:
            domain = expression.AND([domain, [('author_id', '!=', request.env.user.partner_id.id)]])
        elif inbox == 'sent':
            domain = expression.AND([domain, [('author_id', '=', request.env.user.partner_id.id)]])
        else:
            return {
                'error': 'invalid_inbox',
                'error_message': 'Invalid inbox value'
            }

        messages = request.env['mail.message'].sudo().search(domain)

        data = [{
            'id': message.id,
            'subject': message.subject,
            'body': message.body,
            'author': message.author_id.name,
            'author_image': f'/web/image/res.partner/{message.author_id.id}/image_128',
            'date': message.date.strftime('%Y-%m-%d %H:%M:%S'),
            'email_from': message.email_from,
            'res_id': message.res_id,
            'model': message.model,
            'record_name': message.record_name,
            'attachment_ids': message.attachment_ids.ids,
        } for message in messages]

        return data

    @http.route('/my/messages/message/<int:message_id>', type='json', auth="user")
    def handle_message(self, message_id=None, **kw):
        # 1. Seguridad y obtención del mensaje
        domain = self._messages_domain() + [('id', '=', message_id)]
        message = request.env['mail.message'].sudo().search(domain, limit=1)

        if not message:
            return {
                'error': 'not_found',
                'error_message': 'Message not found'
            }

        data = {
            'can_reply': message.author_id.id != request.env.user.partner_id.id,
            'id': message.id,
            'subject': message.subject,
            'body': message.body,
            'author': message.author_id.name,
            'author_image': f'/web/image/res.partner/{message.author_id.id}/image_128',
            'date': message.date.strftime('%Y-%m-%d %H:%M:%S'),
            'email_from': message.email_from,
            'res_id': message.res_id,
            'model': message.model,
            'record_name': message.record_name,
            'attachment_ids': message.attachment_ids.ids,
        }
        return data

    @http.route('/my/messages/reply', type='json', auth="user")
    def reply_message(self, message_id=None, body=None, **kw):
        domain = self._messages_domain() + [('id', '=', message_id)]
        message = request.env['mail.message'].sudo().search(domain, limit=1)

        if not message:
            return {
                'error': 'not_found',
                'error_message': 'Message not found'
            }

        new_message = request.env['mail.message'].sudo().create({
            'subject': message.subject,
            'body': body,
            'author_id': request.env.user.partner_id.id,
            'email_from': request.env.user.email,
            'model': message.model,
            'res_id': message.res_id,
            'message_type': 'email',
            'subtype_id': request.env.ref('mail.mt_comment').id,
        })

        inbox_pid = message.sudo().author_id.id
        
        notif_create_values = {
            'mail_message_id': new_message.id,
            'res_partner_id': inbox_pid,
            'notification_type': 'inbox',
            'notification_status': 'sent',
        }

        new_message.notification_ids = [(0, 0, notif_create_values)]
        
        return {
            'message': 'success',
            'new_message_id': new_message.id,
        }

    @http.route('/my/messages/<int:message_id>/attachments', type='json', auth="user")
    def get_message_attachments(self, message_id, **kw):
        message = request.env['mail.message'].sudo().browse(message_id)

        if not message:
            return {'error': 'not_found', 'error_message': 'Message not found'}

        return [{
            'id': att.id,
            'name': att.name,
            'mimetype': att.mimetype,
            'size': att.file_size,
            'url': f'/my/messages/attachments/{att.id}' 
        } for att in message.attachment_ids]

    @http.route('/my/messages/attachments/<int:attachment_id>', type='http', auth="user")
    def download_attachment(self, attachment_id, **kw):
        attachment = request.env['ir.attachment'].sudo().search([
            ('id', '=', attachment_id)
        ], limit=1)

        if not attachment:
            return request.not_found("Adjunto no encontrado")

        # Decodificar los datos de base64 a bytes
        file_content = base64.b64decode(attachment.datas)
        is_image = attachment.mimetype and attachment.mimetype.startswith('image/')

        headers = [
            ('Content-Type', attachment.mimetype),
            ('Content-Length', len(file_content)),
        ]

        if is_image:
            headers.append(('Content-Disposition', f'inline; filename="{attachment.name}"'))
        else:
            headers.append(('Content-Disposition', f'attachment; filename="{attachment.name}"'))

        return request.make_response(
            file_content, 
            headers=headers
        )