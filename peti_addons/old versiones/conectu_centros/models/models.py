# -*- coding: utf-8 -*-

# from odoo import models, fields, api

# class conectu_ninos(models.Model):
#     _name = 'conectu_ninos.conectu_ninos'
#     _description = 'conectu_ninos.conectu_ninos'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

# -*- coding: utf-8 -*-

from odoo import models, fields, api


class children(models.Model):
     _name = 'conectu_prueba.children'
     _description = 'conectu_ninos.children'

     nombre = fields.Char(string='Nombre', required=True)
     apellido = fields.Char(string='Apellidos', required=True)

     madre_gestante = fields.Selection([('S','Si'),('N','No')],string='¿Viene programa Madre Gestante?')
     nacimiento_fecha = fields.Datetime(string='Fecha de Nacimiento')
     nacionalidad = fields.Char(string='Nacionalidad')
     nacimiento_ciudad = fields.Char(string='Ciudad Nacimiento')
     edad = fields.Char(string='Edad')

     done = fields.Boolean(string='Realizada', readonly=True)



#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100