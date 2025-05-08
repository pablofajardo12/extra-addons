# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ConectuNinosRegisterHistoryLine(models.Model):
    _name = 'conectu_ninos.register.history.line'
    _description = 'Linea de historial de registro'
    date = fields.Date(string='Fecha')
    children_id = fields.Many2one('conectu_ninos.children', string='Niño')
