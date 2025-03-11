# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class ChildrenMassiveMessage(models.Model):
    _name = 'children.massive.message'
    _description = 'Children Massive Message'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'subject'

    name = fields.Char(
        string='Name',
        compute='_compute_name',
        store=True,
        index=True
    )
    subject = fields.Char(
        string='Asunto',
        required=True,
        tracking=True
    )
    body_html = fields.Html(
        string='Mensaje',
        required=True,
        sanitize=True
    )
    centros = fields.Many2many(
        'conectu_centros.school',
        string='Centros',
        tracking=True
    )
    grupos = fields.Many2many(
        'conectu_centros.grupos',
        string='Grupos',
        tracking=True,
        domain=lambda self: [('id', 'in', self._get_user_centros())]
    )
    
    @api.model
    def _get_user_centros(self):
        #ajusta lógica es que el usuario esté en el grupo
        maestro =  self.env['hr.employee'].search([('user_id','=',self.env.user.id)])
        grupos = self.env['conectu_centros.grupos'].search([('user_id','=',self.env.user.id)])
        #grupos = maestro.grupos_asignados
        return grupos.ids      
    state = fields.Selection([
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('cancelled', 'Cancelled')
    ], string='State', default='draft')
    first_message_id = fields.Many2one(
        'mail.message',
        string='Primer Mensaje',
        readonly=True
    )
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'children_massive_message_attachment_rel',  # Cambiado el nombre de la tabla relacional
        'message_id',                              # Cambiado el nombre de la columna
        'attachment_id',
        string='Adjuntos'
    )
    recipient_count = fields.Integer(
        string='Recipients Count',
        compute='_compute_recipient_count',
        store=True
    )

    @api.depends('subject')
    def _compute_name(self):
        for record in self:
            record.name = record.subject or _('New Message')

    @api.depends('grupos')
    def _compute_recipient_count(self):
        for record in self:
            record.recipient_count = len(record.grupos)

    def action_send_message(self):
        self.ensure_one()
        # if not self.grupos:
        #     raise UserError(_('You must select at least one group to send the message.'))

        try:
            # Corregimos cómo manejamos los attachments
            attachments = [(4, attachment.id) for attachment in self.attachment_ids]
            
            message = self.message_post(
                subject=self.subject,
                body=self.body_html,
                subtype_id=self.env.ref('mail.mt_comment').id,
                attachment_ids=self.attachment_ids.ids,
                message_type='notification',
            )
            
            self.first_message_id = message
            self.state = 'sent'
            
            # return {
            #     'type': 'ir.actions.client',
            #     'tag': 'display_notification',
            #     'params': {
            #         'title': _('Success'),
            #         'message': _('Message sent successfully!'),
            #         'type': 'success',
            #         'sticky': False,
            #     }
            # }
        except Exception as e:
            raise UserError(_('Error sending message: %s') % str(e))

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def unlink(self):
        # if any(record.state == 'sent' for record in self):
        #     raise UserError(_('No se puede eliminar un mensaje enviado.'))
        return super(ChildrenMassiveMessage, self).unlink()


class IrAttachment(models.Model):
    _inherit = 'ir.attachment'

    message_ids = fields.Many2many(        
        'children.massive.message',
        'children_massive_message_attachment_rel',  
        'attachment_id',
        'message_id',                        
        string='Massive Messages'
    )