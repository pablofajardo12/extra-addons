# See LICENSE file for full copyright and licensing details.


from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource

from . import school


class DetalleTarifa(models.Model):
    '''Defining a student information.'''

    _name = 'tarifa.detalle'
    _rec_name = 'name'  

    name = fields.Char(string='Nombre', compute='_compute_name', store=True)
    tarifa_id = fields.Many2one('school.tarifa', string='Tarifa', required=True,  ondelete="cascade",)
    concepto_id =  fields.Many2one( 'detalle.concepto', string='Concepto', ondelete='cascade',)
    valor =  fields.Integer(string='Valor', )


    @api.constrains('concepto_id', 'tarifa_id')
    def _check_unique_detalle_tarifa(self):
        for record in self:
            if self.search_count([('concepto_id', '=', record.concepto_id.id), ('tarifa_id', '=', record.tarifa_id.id)]) > 1:
                raise ValidationError('Ya existe una tarifa relacionada con este concepto')
                
    @api.constrains('valor')
    def _check_positive_valor(self):
        for record in self:
            if record.valor < 1:
                raise ValidationError('El valor debe ser mayor a 0')

    @api.depends('concepto_id', 'concepto_id.name')
    def _compute_name(self):
        for record in self:
            record.name = record.concepto_id.name if record.concepto_id else ''

    
    

class DetalleConcepto(models.Model):
      _name = 'detalle.concepto'

      _description = "Tipo de clasificaciones para cada tipo de novedad"
      _order = 'name'
      name = fields.Char('Concepto')
      periodicidad = fields.Selection([('anual', 'Anual'),('mensual','Mensual'), ('diario','Diario') ], 'Periodicidad' , default='mensual',required=True)
      producto_id = fields.Many2one(string='Producto para facturar', comodel_name='product.product', ondelete='cascade', )
      

