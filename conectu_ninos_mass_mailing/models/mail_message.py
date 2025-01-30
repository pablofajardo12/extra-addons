# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _
from markupsafe import Markup

class MailMessage(models.Model):
    _inherit = 'mail.message'

    centros = fields.Many2many('conectu_centros.school', string='Centros')
    grupos = fields.Many2many('conectu_centros.grupos', string='Grupos', domain="[('centro_gru_id', 'in', centros)]")
    is_children_mass_mailing = fields.Boolean(string='Is Children Mass Mailing', readonly=True)

    body_preview = fields.Text(string='Body Preview', compute='_compute_body_preview')

    def _compute_body_preview(self):
        for record in self:
            record.body_preview = Markup(record.body).striptags().replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')[:100]