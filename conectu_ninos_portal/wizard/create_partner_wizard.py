# -*- coding: utf-8 -*-
# Copyright 2025 Sinova S.A.S

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class CreatePartnerWizard(models.TransientModel):
    _name = 'create.partner.wizard'
    
    name = fields.Char(string="Nombre", required=True)
    identification_document = fields.Char(string="Documento de Identidad", required=True)
    email = fields.Char(string="Correo Electrónico")
    familiar_type = fields.Char()
    child_id = fields.Many2one('conectu_ninos.children')
    create_new = fields.Boolean(string="Crear nuevo familiar", default=True)
    create_portal_user = fields.Boolean(string="Crear usuario en el portal", default=True)
    send_invitation = fields.Boolean(string="Enviar invitación por correo", default=True)

    def action_create_partner(self):
        if self.create_new:
            partner = self.env['res.partner'].create({
                'name': self.name,
                'identification_document': self.identification_document,
                'email': self.email
            })
            if self.familiar_type == '1':
                self.child_id.familiar1 = partner
                if not self.child_id.correo_fam1:
                    self.child_id.correo_fam1 = self.email

            else:
                self.child_id.familiar2 = partner
                if not self.child_id.correo_fam2:
                    self.child_id.correo_fam2 = self.email

            if self.create_portal_user:
                if not self.email:
                    raise UserError(_("Debe ingresar un correo electrónico para crear un usuario en el portal"))

                user = self.env['res.users'].create({
                    'name': self.name,
                    'login': self.email,
                    'partner_id': partner.id,
                    'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])]
                })

                # Enviar invitación al usuario
                if self.send_invitation:
                    user.action_reset_password()

                if self.familiar_type == '1':
                    self.child_id.user_id = user.id
                else:
                    self.child_id.user_id_fam2 = user.id

        return {'type': 'ir.actions.act_window_close'}