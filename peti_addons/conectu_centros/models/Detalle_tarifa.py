# See LICENSE file for full copyright and licensing details.


from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource

from . import school


class DetalleTarifa(models.Model):
    '''Defining a student information.'''

    _name = 'tarifa.detalle'
    tarifa_id = fields.Many2one('school.tarifa', string='Tarifa', required=True,  ondelete="cascade",)
    concepto_id =  fields.Many2one( 'detalle.concepto', string='Concepto', ondelete='cascade',)
    valor =  fields.Integer(string='Valor', )

    
    

class DetalleConcepto(models.Model):
      _name = 'detalle.concepto'

      _description = "Tipo de clasificiaciones para cada tipo de novedad"
      _order = 'name'
      name = fields.Char('Concepto')

