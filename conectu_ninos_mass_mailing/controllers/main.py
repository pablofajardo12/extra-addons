# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import http
from odoo.addons.portal.controllers.mail import PortalChatter, _check_special_access, Forbidden
from odoo.osv import expression
from odoo.http import request


# class PortalChatter(PortalChatter):

#     def portal_message_fetch(self, res_model, res_id, domain=False, limit=10, offset=0, **kw):
#         if not domain:
#             domain = []

#         model = http.request.env[res_model]
#         field = model._fields['website_message_ids']
        
#         if res_model != 'conectu_ninos.children':
#             return super(PortalChatter, self).portal_message_fetch(res_model, res_id, domain, limit, offset, **kw)

#         # Modificación específica para el modelo de niños
#         if res_model == 'conectu_ninos.children':
#             domain = expression.OR([
#                 domain,
#                 [
#                     '|',
#                     ('is_children_mass_mailing', '=', True),
#                     '&',
#                     ('model', '=', res_model),
#                     ('res_id', '=', res_id)
#                 ]
#             ])

#         messages_domain = [
#             '|',
#             ('body', '!=', ''),
#             ('attachment_ids', '!=', False)
#         ]

#         if res_model == 'conectu_ninos.children':
#             domain = expression.AND([
#                 domain,
#                 messages_domain,
#             ])

#         Message = http.request.env['mail.message'].sudo()
#         messages = Message.search(domain, limit=limit, offset=offset)

#         children = http.request.env['conectu_ninos.children'].sudo().search([
#             '|',
#             ('familiar1', '=', request.env.user.partner_id.id),
#             ('familiar2', '=', request.env.user.partner_id.id)
#         ])

#         school_ids = children.mapped('school_id').ids

#         grupos_ids = children.mapped('grupo_id').ids

#         messages = messages.filtered(
#             lambda message: any(
#                 school_id in message.centros.ids for school_id in school_ids) if message.centros else True
#         )
#         messages = messages.filtered(
#             lambda message: any(
#                 group_id in message.grupos.ids for group_id in grupos_ids) if message.grupos else True
#         )
#         messages = messages.filtered(
#             lambda message: message.partner_ids.ids == [] or request.env.user.partner_id.id in message.partner_ids.ids
#         )

#         return {
#             'messages': messages.portal_message_format(),
#             'message_count': Message.search_count(domain)
#         }
