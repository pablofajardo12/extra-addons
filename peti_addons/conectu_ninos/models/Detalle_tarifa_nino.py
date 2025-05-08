# See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource



class Ninotarifadetalle(models.Model):
    '''Defining a student information.'''

    _name = 'children.tarifa.line'

    tarifa_nino_id = fields.Many2one('children.tarifa', string='Tarifa_niño', required=True,  ondelete="cascade",)

    children_id = fields.Many2one(related='tarifa_nino_id.children_id', string='Niño',index=True, required=True,  ondelete="cascade", )

    tarifa_id = fields.Many2one('tarifa.detalle', string='Tarifa Detalle', required=True, domain="[('tarifa_id.year','=' , parent.year),('tarifa_id.Jornada','=',parent.jornada), ('concepto_id.periodicidad','=',parent.tipo_tarifa)]")
 
    concepto = fields.Char(related='tarifa_id.concepto_id.name', string='Concepto', readonly=True)  

    valor = fields.Integer(related='tarifa_id.valor', string='Valor', readonly=True)

    periodicidad =  fields.Selection(related='tarifa_id.concepto_id.periodicidad', string='Concepto', readonly=True)

    descuento = fields.Integer('Descuento a aplicar')

    total = fields.Integer('Total Linea' , compute="_calcula_total")

    pagado = fields.Boolean('Pagado' , default=False)



    @api.depends('valor', 'descuento')
    def _calcula_total(self):
        for rec in self:
            rec.total = rec.valor
            if rec.descuento and rec.valor:
                rec.total = rec.valor - rec.descuento


    @api.constrains('tarifa_nino_id', 'tarifa_id')
    def _check_unique_detalle_tarifa(self):
        for record in self:
            if self.search_count([('tarifa_id', '=', record.tarifa_id.id), ('tarifa_nino_id', '=', record.tarifa_nino_id.id)]) > 1:
                raise ValidationError('Ya existe una tarifa relacionada con este concepto')
