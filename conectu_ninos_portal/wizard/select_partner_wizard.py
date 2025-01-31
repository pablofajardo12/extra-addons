# -*- coding: utf-8 -*-
# Copyright 2025 Sinova S.A.S

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class SelectPartnerWizard(models.TransientModel):
    _name = 'select.partner.wizard'
    
    partner_ids = fields.Many2many('res.partner', string="Coincidencias")
    selected_partner = fields.Many2one('res.partner', string="Seleccionar Familiar")
    original_name = fields.Char()
    original_document = fields.Char()
    familiar_type = fields.Char()
    child_id = fields.Many2one('conectu_ninos.children')

    def action_select_partner(self):
        if self.familiar_type == '1':
            self.child_id.familiar1 = self.selected_partner
        else:
            self.child_id.familiar2 = self.selected_partner
        return {'type': 'ir.actions.act_window_close'}