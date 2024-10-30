from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource

import datetime


class Ninotarifa(models.Model):
    '''Defining a student information.'''

    _name = 'children.tarifa'

    _rec_name = "name"

    name = fields.Char(string='Nombre', compute='_compute_name', store=True)

    year = fields.Char('Año', required=True,
                       help='Año ',default=lambda self: str(fields.Date.today().year))
    month = fields.Selection(selection=[('1', 'Enero'), ('2', 'Febrero'), ('3', 'Marzo'), ('4', 'Abril'), ('5', 'Mayo'), ('6', 'Junio'),
         ('7', 'Julio'),('8', 'Agosto'), ('9', 'Septiembre'), ('10', 'Octubre'), ('11', 'Noviembre'), ('12', 'Diciembre')], string="Mes" )  

    children_id = fields.Many2one('conectu_ninos.children', string='Niño',index=True, required=True,  ondelete="cascade", )

    detalle_ids = fields.One2many('children.tarifa.line', 'tarifa_nino_id', string='Detalles Tarifa', copy=True,)

    tipo_tarifa = fields.Selection([
        ('anual', 'Anual'),
        ('mensual', 'Mensual')
    ], string="Tipo de Tarifa", required=True, default='mensual')

    jornada = fields.Selection(related='children_id.jornada', string='Jornada', readonly=True)

    total = fields.Integer('total', compute='_compute_total_tarifa')



    def action_open_detalle_tarifa_nino_form(self):
        form_view_id = self.env.ref(
            'conectu_ninos.view_detalle_tarifa_nino_form').id
        return {
            'type': 'ir.actions.act_window',
            'name': 'Detalles tarifa',
            'res_model': 'children.tarifa',
            'view_mode': 'form',
            'res_id': self.id,  # ID del registro actual
            'target': 'new',
            'views': [(form_view_id, 'form')],
        }

    @api.model
    def default_get(self, fields_list):
        res = super(Ninotarifa, self).default_get(fields_list)
        if self.env.context.get('default_tipo_tarifa'):
            res['tipo_tarifa'] = self.env.context.get('default_tipo_tarifa')
        return res
    
    @api.depends('detalle_ids')
    def _compute_total_tarifa(self):
        for rec in self:
            rec.total = 0
            for line in rec.detalle_ids:
                rec.total += line.total

    @api.constrains('year', 'children_id','month')
    def _check_unique_tarifa(self):
        for record in self:
            if self.search_count([('year', '=', record.year), ('children_id', '=', record.children_id.id), ('month' , '=' , record.month)]) > 1:
                if record.month:
                    raise ValidationError('La tarifa ya existe para este año y mes.')
                raise ValidationError('La tarifa ya existe para este año y niño.')

    @api.depends('year', 'month' , 'children_id')
    def _compute_name(self):
        for record in self:
            mes = record.month if record.month else ''
            anio = record.year if record.year else ''
            record.name = record.children_id.nombre_completo + ' ' + anio  + ' ' + mes   if record.children_id else ''


    



    