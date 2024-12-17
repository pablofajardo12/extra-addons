# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _

class MailMessage(models.Model):
    _inherit = 'mail.message'

    centros = fields.Many2many('conectu_centros.school', string='Centros')
    grupos = fields.Many2many('conectu_centros.grupos', string='Grupos', domain="[('centro_gru_id', 'in', centros)]")
    is_children_mass_mailing = fields.Boolean(string='Is Children Mass Mailing', readonly=True)