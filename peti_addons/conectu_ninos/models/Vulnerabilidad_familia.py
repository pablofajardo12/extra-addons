
# See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
import datetime


class Vulnerabilidadfamilias(models.Model):
    _name = 'conectu_ninos.vulnerabilidad_familia'
    _description = 'perfiles vulnerabilidad familia'

    
    name = fields.Char('Perfil vulnerabilidad ')