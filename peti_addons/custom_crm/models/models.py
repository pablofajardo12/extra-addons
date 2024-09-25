# -*- coding: utf-8 -*-

from odoo import models, fields, api


class Visit(models.Model):
     _name = 'custom_crm.visit'
     _description = 'Visit'

     name = fields.Char(String='Descripción ')
     customer = fields.Char(String='Cliente ')
     date = fields.Datetime(string='Fecha')
     type = fields.Selection([('P', 'Presencial'), ('W', 'Whatsapp'), ('T', 'Telefonico')], string='Tipo',
                             required=True)
     done = fields.Boolean(string='Realizada', readonly=True)

     def toggle_state(self):
          self.done = not self.done

#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
