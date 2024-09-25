# See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class PeriodosCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "centros.periodos"
    _description = "Periodos del centro"
    
    periodo_id = fields.Many2one('conectu_centros.school', 'Periodo',
                                   help='Student reference')

    year = fields.Char('Año', required=True,
                        help='Año del Periodo ')
    calendario = fields.Char('Calendario', required=True,
                          help='Calendario Academico')
    observacion = fields.Char('Observación', help='observación del periodo')

    estado = fields.Selection([('Vigente', 'Vigente'), ('Cerrado', 'Cerrado')],
                              'Estado',  help='Estado Periodo')