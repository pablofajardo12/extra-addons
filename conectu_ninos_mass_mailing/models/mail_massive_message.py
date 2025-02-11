# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ChildrenMassiveMessage(models.Model):
    _name = 'children.massive.message'
    _description = 'Children Massive Message'
    _inherit = 'mail.thread'
    _rec_name = 'subject'

    name = fields.Char(string='Name', compute='_compute_name', store=True)
    subject = fields.Char(string='Asunto', required=True)
    body_html = fields.Html(string='Mensaje', required=True)
    centros = fields.Many2many('conectu_centros.school', string='Centros')
    grupos = fields.Many2many(
        'conectu_centros.grupos', string='Grupos', domain="[('centro_gru_id', 'in', centros)]")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('sent', 'Sent'),
    ], string='State', default='draft')
    first_message_id = fields.Many2one('mail.message', string='First Message', readonly=True)

    def _compute_name(self):
        for record in self:
            record.name = record.subject

    def send_massive_message(self):
        self.ensure_one()
        self.message_post(
            subject=self.subject,
            body=self.body_html,
            subtype_id=self.env.ref('mail.mt_comment').id,
            partner_ids=[],
            message_type='notification',
        )
        self.first_message_id = self.message_ids[0]

        self.state = 'sent'
        return True
