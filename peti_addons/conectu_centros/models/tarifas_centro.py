# See LICENSE file for full copyright and licensing details.


from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource

from . import school


class Centrotarifa(models.Model):
    '''Defining a student information.'''

    _name = 'school.tarifa'

    year = fields.Char('Año', required=True,
                       help='Año ')
    Jornada = fields.Selection(selection=[('media', 'Media Jornada (7:30am - 12pm)'), ('completa', 'Jornada Completa (7:30am - 3pm)'),
                                          ('extendida', 'Jornada Extendida (7:30am - 5pm)')], string="Jornada")

    detalle_ids = fields.One2many('tarifa.detalle', 'tarifa_id', string='Detalles Tarifa', copy=True,)

    centro_tar_id = fields.Many2one('conectu_centros.school', string='Centro',index=True, required=True,  ondelete="cascade", check_company=True, )



    def action_open_detalle_tarifa_form(self):
        form_view_id = self.env.ref(
            'conectu_centros.view_detalle_tarifa_form').id
        return {
            'type': 'ir.actions.act_window',
            'name': 'Detalles tarifa',
            'res_model': 'school.tarifa',
            'view_mode': 'form',
            'res_id': self.id,  # ID del registro actual
            'target': 'new',
            'views': [(form_view_id, 'form')],
        }

    @api.constrains('year', 'centro_tar_id','Jornada')
    def _check_unique_tarifa(self):
        for record in self:
            if self.search_count([('year', '=', record.year), ('centro_tar_id', '=', record.centro_tar_id.id), ('Jornada' , '=' , record.Jornada)]) > 1:
                raise ValidationError('La tarifa ya existe para este año y centro.')