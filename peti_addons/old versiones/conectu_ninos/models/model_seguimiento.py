# -*- coding: utf-8 -*-

import calendar
from contextlib import nullcontext
from email.policy import default
from optparse import Values
import re
import base64
from tracemalloc import DomainFilter
from xml.sax import default_parser_list

from dateutil.relativedelta import relativedelta
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
from odoo.tools.translate import _
from odoo import models, fields, api

# from lxml import etree
# added import statement in try-except because when server runs on
# windows operating system issue arise because this library is not in Windows.
try:
    from odoo.tools import image_colorize
except:
    image_colorize = False

# Para asignacion dinamica de opciones del FIELD
seleccion_diagnostico = [
    ('0', 'NEI'),
    ('33', 'Logra'),
    ('66', 'Avanza'),
    ('100', 'Logra')
]
seleccion_periodico = [
    ('33', 'Logra'),
    ('66', 'Avanza'),
    ('100', 'Logra')
]


class SegSonadores0(models.Model):
    _name = "conectu_ninos.seg_sonadores0"
    _description = "Registro Seguimiento periodico Nivel Soñadores 0-3"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores0')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores0'],
            'docs': self.env['conectu_ninos.seg_sonadores0'].browse(docids)
        }

    # calcula promedio de indicadores

    @api.depends("periodo")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(rec.indicador_proc3) + int(
                rec.indicador_proc4)) / 4
            rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8)) / 4
            rec.prom_socioafectiva = (int(rec.indicador_proc9) + int(rec.indicador_proc10) + int(
                rec.indicador_proc11) + int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14)) / 6
            rec.prom_corporal = (int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23)) / 9
            rec.prom_corporalmov = (int(rec.indicador_proc24) + int(rec.indicador_proc25)) + (
                    int(rec.indicador_proc26) + int(rec.indicador_proc27)) / 4
            rec.prom_general = (
                                       rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva + rec.prom_corporalmov + rec.prom_corporal) / 5

    @api.onchange("periodo")
    def _consulta_edad(self):
        self.edad = self.nino_seg_id.edad
        self.nombre_nino = self.nino_seg_id.nombre
        self.apellido_nino = self.nino_seg_id.apellido
        self.foto = self.nino_seg_id.foto

    @api.depends('indicador_proc1', 'valores_diagnostico', 'valores_periodico')
    def _compute_position(self):
        for rec in self:
            if rec.periodo == 'Diagnostico':
                rec.indicador_proc1 = rec.valores_diagnostico
            elif rec.periodo == 'Primero':
                rec.indicador_proc1 = rec.valores_periodico
            else:
                rec.indicador_proc1 = False

    @api.onchange('indicador_proc1', 'periodo')
    def _control_seguimiento1(self):
        if self.indicador_proc1 == '0' and self.periodo != 'Diagnostico':
            raise UserError("La opcion NEI solo se utiliza en el informe Diagnóstico")

    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('hr', 'static/src/img',
                                         'default_image.png')
        return base64.b64encode(open(image_path, 'rb').read())

    # DEFINE  CAMPOS DEL FORMULARIO
    foto = fields.Binary('Foto', help='Adjunte Fotografia')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')

    nombre_nino = fields.Char(string='Nombres')
    apellido_nino = fields.Char(string='Apellidos')
    edad = fields.Integer(string='Edad')
    centro = fields.Char('Centro')
    maestro1 = fields.Char('Maestro')
    maestro2 = fields.Char('Maestro')
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnostico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Mes cuando se identificó la alerta ', required=True)
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    estado_informe = fields.Selection([('Borrador', 'Borrador'), ('Publicado', 'Publicado')], 'Estado',
                                      default='Borrador')

    numero1 = fields.Integer(string='numero1', help='Edad del contacto')
    numero2 = fields.Integer(string='numero2', help='Edad del contacto')
    numero3 = fields.Integer(string='numero3', help='Edad del contacto')

    valores_diagnostico = fields.Selection(selection=seleccion_diagnostico, string='Valores Diagnostico')
    valores_periodico = fields.Selection(selection=seleccion_periodico, string='Valores Periodico')
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio General', help='Promedio General de Desarrollo', stored=True)

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA'), ('66', 'AVANZA'), ('99', 'LOGRA')],
                                       'Percepción auditiva1', required=True)
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA'), ('66', 'AVANZA'), ('99', 'LOGRA')],
                                       'Percepción auditiva2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA'), ('66', 'AVANZA'), ('99', 'LOGRA')],
                                       'Percepción auditiva - olfativa', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA'), ('66', 'AVANZA'), ('99', 'LOGRA')],
                                       'Percepción visual', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION COMUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión emocional', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión gestual', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión oral1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión oral2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Exploración1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vínculo afectivo -Autorregulación1',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vínculo afectivo -Autorregulación2',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vínculo afectivo -Autorregulación3',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vínculo emocional1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vínculo emocional2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva', help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal  y espacial1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal  y espacial2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Actos reflejos1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Actos reflejos2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Actos reflejos3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Actos reflejos4', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia Corporal', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Adquisición del tono muscular1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Adquisición del tono muscular2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal', help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Reflejo de prensión', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Corporal Movimiento', help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sensibilidad–Sentido estético', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Creatividad', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa', help='Edad del contacto', stored=True)

    # @api.depends('indicador_prueba')
    # def _cognitiva(self):
    #   '''Method to calculate student age'''
    #  for rec in self:
    #     rec.prom_cognitiva = 0
    #    calculo = (indicador_prueba + 100)
    #   if calculo > 0.0:
    #      rec.prom_cognitiva = calculo


class SegSonadores4(models.Model):
    _name = "conectu_ninos.seg_sonadores4"
    _description = "Registro Seguimiento periodico Nivel Soñadores 4-6"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores4')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores4'],
            'docs': self.env['conectu_ninos.seg_sonadores4'].browse(docids)
        }

    @api.depends("periodo")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(rec.indicador_proc3) + int(
                rec.indicador_proc4) + int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7)) / 7
            rec.prom_comunicativa = (int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 2
            rec.prom_socioafectiva = (int(rec.indicador_proc10) + int(
                rec.indicador_proc11)) / 2
            rec.prom_corporal = (int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22)) / 11
            rec.prom_corporalmov = (int(rec.indicador_proc23) + int(rec.indicador_proc24) + int(
                rec.indicador_proc25)) / 3
            rec.prom_creativa = (int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(rec.indicador_proc28)) / 3
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnostico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', )
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')], 'Memoria',
                                       help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción Auditiva', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción Visual1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción Auditiva y Visual', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción Visual2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción sensorial', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Atención-Discriminación', help='Mes cuando se identificó la alerta ',
                                       default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION COMUNICATIVA

    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión gestual', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión oral', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Afectivo-Interpretación', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Socialización primaria', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal  y espacial', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Exploración táctil–Reflejos de agarre1',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Exploración táctil–Reflejos de agarre2',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Exploración táctil–Reflejos de agarre3',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Exploración táctil–Reflejos de agarre4',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia Corporal1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia Corporal2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Tono Muscular1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Tono Muscular2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Tono Muscular3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Tono Muscular4', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Cognitiva', help='Edad del contacto',
                                   stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Prensión1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Prensión2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Prensión3', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension corporal-mov',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Exploración de objetos–Creatividad',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sensibilidad', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa', help='Edad del contacto',
                                   stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)

    # @api.depends('indicador_proc1, indicador_proc2,indicador_proc3,indicador_proc4')
    #  def _comunicativa(self):
    #     '''Method to calculate student '''
    #    for rec in self:
    #       calculo = indicador_proc1 + indicador_proc2
    #      if calculo > 0.0:
    #         rec.prom_cognitiva = calculo


class SegSonadores7(models.Model):
    _name = "conectu_ninos.seg_sonadores7"
    _description = "Registro Seguimiento periodico Nivel Soñadores 7-12"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores7')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores7'],
            'docs': self.env['conectu_ninos.seg_sonadores7'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3)) / 3
            rec.prom_comunicativa = (int(rec.indicador_proc4) + int(rec.indicador_proc5) + int(
                rec.indicador_proc6) + int(rec.indicador_proc7) + int(rec.indicador_proc8) + int(
                rec.indicador_proc9) + int(
                rec.indicador_proc10)) / 7
            rec.prom_socioafectiva = (int(rec.indicador_proc11) + int(rec.indicador_proc12) + int(
                rec.indicador_proc13) + int(
                rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16)) / 6
            rec.prom_corporal = (int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23)) / 7
            rec.prom_corporalmov = (int(rec.indicador_proc24) + int(rec.indicador_proc25)) + (
                    int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(rec.indicador_proc28)) / 5
            rec.prom_creativa = (int(rec.indicador_proc29) + int(rec.indicador_proc30)) / 2
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Percepción', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Relación con el entorno–Experimentación',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de permanencia–Relación con el entorno',
                                       help='Mes cuando se identificó la alerta ', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION COMUNICATIVA
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Lenguaje verbal', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Desarrollo fonético-Entonación', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Entonación', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Vocalización–Desarrollo fonético',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Expresión gestual', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Vocalización–Expresión gestual y corporal',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Vocalización', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Afectividad–Construcción de vínculos afectivos',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Reconocimiento del entorno–Construcción de la realidad',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autonomía', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Identidad–Relación con los otros',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal  y espacial Relación con el espacio',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia corporal1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia corporal2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotor Motricidad gruesa1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotor Motricidad gruesa2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación Motricidad fina1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación Motricidad fina2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación Motricidad fina3', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Corporal-Movimiento',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sensibilidad-Percepción', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)


class SegCaminadores(models.Model):
    _name = "conectu_ninos.seg_caminadores"
    _description = "Registro Seguimiento periodico Nivel Caminadores"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_caminadores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_caminadores'],
            'docs': self.env['conectu_ninos.seg_caminadores'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4)) / 4
            rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 5
            rec.prom_socioafectiva = (int(rec.indicador_proc10) + int(
                rec.indicador_proc11) + int(rec.indicador_proc12) + int(rec.indicador_proc13)) / 4
            rec.prom_corporal = (int(rec.indicador_proc14) + int(rec.indicador_proc15) + int(
                rec.indicador_proc16) + int(
                rec.indicador_proc17)) / 4
            rec.prom_corporalmov = (int(rec.indicador_proc18) + int(rec.indicador_proc19)) / 2
            rec.prom_creativa = (int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23)) / 4
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de cantidad', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de tipo lógico-Percepción',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción espacio-temporal', help='Mes cuando se identificó la alerta ',
                                       default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION COMUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Comunicación verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Expresión verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad-Lenguaje verbal-Gramática',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Acercamiento al Lenguaje gráfico–Lenguaje escrito–Lenguaje gráfico',
                                       help='Seleccione valor', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Seleccione valor', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Identidad', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autonomía', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia–Toma de decisiones',
                                        help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial', help='Seleccione valor', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural-Tonicidad', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras', help='Seleccione valor', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Coporal-Movimiento',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión-Creatividad', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de conflictos-Percepción',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sentido estético', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)


class SegExploradores(models.Model):
    _name = "conectu_ninos.seg_exploradores"
    _description = "Registro Seguimiento periodico Nivel Exploradores"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_exploradores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_exploradores'],
            'docs': self.env['conectu_ninos.seg_exploradores'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4)) / 4
            rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8) + int(rec.indicador_proc9) + int(
                rec.indicador_proc10) + int(
                rec.indicador_proc11)) / 7
            rec.prom_socioafectiva = (int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16)) / 5
            rec.prom_corporal = (int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) / 9
            rec.prom_corporalmov = (int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                rec.indicador_proc28) + int(rec.indicador_proc29) + int(
                rec.indicador_proc30) + int(rec.indicador_proc31) + int(
                rec.indicador_proc32) + int(rec.indicador_proc33) + int(
                rec.indicador_proc34) + int(rec.indicador_proc35) + int(
                rec.indicador_proc36) + int(rec.indicador_proc37)) / 12
            rec.prom_creativa = (int(rec.indicador_proc38) + int(rec.indicador_proc39) + int(
                rec.indicador_proc40) + int(rec.indicador_proc41)) / 4
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de cantidad', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de tipo lógico-Percepción',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción espacio-temporal', help='Mes cuando se identificó la alerta ',
                                       default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION CONUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Comunicación verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Expresión verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad-Lenguaje verbal-Gramática',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Acercamiento al Lenguaje gráfico–Lenguaje escrito',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lenguaje gráfico1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lenguaje gráfico2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Seleccione valor', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Identidad', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autonomía', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia–Toma de decisiones',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Comunicativa',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial1', help='Seleccione valor', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial2',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial3',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial4',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural-Tonicidad1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural-Tonicidad2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras1', help='Seleccione valor', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras4', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras5', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc31 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras6', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc32 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras7', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc33 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras8', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc34 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras9', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc35 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc36 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc37 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación3', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Corporal-Movimiento',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc38 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc39 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión-Creatividad', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc40 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de conflictos-Percepción',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc41 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sentido estético', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)


class SegAventureros(models.Model):
    _name = "conectu_ninos.seg_aventureros"
    _description = "Registro Seguimiento periodico Nivel Aventureros"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_aventureros')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_aventureros'],
            'docs': self.env['conectu_ninos.seg_aventureros'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4) + int(rec.indicador_proc5) + int(
                rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 9
            rec.prom_comunicativa = (int(rec.indicador_proc10) + int(
                rec.indicador_proc11) + int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14)) / 5
            rec.prom_socioafectiva = (int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20)) / 6
            rec.prom_corporal = (int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) + (
                                        int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                                    rec.indicador_proc28) + int(rec.indicador_proc29) + int(rec.indicador_proc30)) / 10
            rec.prom_corporalmov = (int(rec.indicador_proc31) + int(rec.indicador_proc32) + int(
                rec.indicador_proc33) + int(rec.indicador_proc34) + int(rec.indicador_proc35) + int(
                rec.indicador_proc36) + int(rec.indicador_proc37)) / 7
            rec.prom_creativa = (int(rec.indicador_proc38) + int(rec.indicador_proc39) + int(
                rec.indicador_proc40) + int(rec.indicador_proc41)) / 4
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Clasificación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción temporal', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Predicción,Inferencia,planeación,construcción de hipótesis',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Representación grafica', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción numérica', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Numero geométrica', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción espacio Temporal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción medida', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION CONUNICATIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Oralidad', help='Seleccione valor', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lectura1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Escritura', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Desarrollo  grafico', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lectura2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Juego Cooperativo', help='Seleccione valor', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Construcción de  identidad', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autorregulación', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Procesos de Autonomía', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Construcción de  vínculos', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Comunicación', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial1', help='Seleccione valor', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial3', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial4', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia corporal1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc31 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras1', help='Seleccione valor', default='0')
    indicador_proc32 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc33 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc34 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras4', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc35 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'De manipulación1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc36 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'De manipulación2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc37 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'De manipulación3', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Corporal-Mov',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc38 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc39 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Percepción', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc40 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Recursividad', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc41 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de problemas', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)


class SegInvestigadores(models.Model):
    _name = "conectu_ninos.seg_investigadores"
    _description = "Registro Seguimiento periodico Nivel Investigadores"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_investigadores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_investigadores'],
            'docs': self.env['conectu_ninos.seg_investigadores'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4) + int(rec.indicador_proc5) + int(
                rec.indicador_proc6)) / 6
            rec.prom_comunicativa = (int(rec.indicador_proc7) + int(rec.indicador_proc8) + int(
                rec.indicador_proc9) + int(
                rec.indicador_proc10) + int(rec.indicador_proc11)) / 5
            rec.prom_socioafectiva = (+ int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14) + int(rec.indicador_proc15)) / 4
            rec.prom_corporal = (int(rec.indicador_proc16) + int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22)) / 7
            rec.prom_corporalmov = (int(rec.indicador_proc23) + int(rec.indicador_proc24) + int(
                rec.indicador_proc25)) + (
                                           int(rec.indicador_proc26) + int(rec.indicador_proc27)) / 5
            rec.prom_creativa = (int(rec.indicador_proc28)) + (
                    int(rec.indicador_proc29) + int(rec.indicador_proc30)) / 3
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe Periodico', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Seriación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción Geométrica', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción Numérica', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción medida', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción espacio-temporal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Planeación, Predicción, Inferencia',
                                       help='Mes cuando se identificó la alerta ', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION CONUNICATIVA
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad y procesos de lectura', help='Seleccione valor', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Escritura1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Escritura2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autorregulación', help='Seleccione valor', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de conflictos', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Toma de decisiones', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autonomía', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial 1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial 2', help='Seleccione valor', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación espacial 3', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo 1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo 2', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Conciencia corporal', help='Mes cuando se identificó la alerta ',
                                        default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras1', help='Seleccione valor', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'De manipulación1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'De manipulación2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_corporalmov = fields.Text(string='Observación Maestros:')
    prom_corporalmov = fields.Integer(string='Dimension Corporal-Movimiento',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de problemas', help='Seleccione valor', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión2', help='Mes cuando se identificó la alerta ', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)


class SegMadres(models.Model):
    _name = "conectu_ninos.seg_madres"
    _description = "Registro Seguimiento periodico Madres Gestantes"
    _rec_name = 'id'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_madres')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_madres'],
            'docs': self.env['conectu_ninos.seg_madres'].browse(docids)
        }

    @api.depends("mes")
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4)) / 4
            rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8) + int(rec.indicador_proc9) + int(
                rec.indicador_proc10) + int(
                rec.indicador_proc11)) / 7
            rec.prom_socioafectiva = (int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16)) / 5
            rec.prom_corporal = (int(
                rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) / 9
            rec.prom_corporalmov = (int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                rec.indicador_proc28) + int(rec.indicador_proc29) + int(rec.indicador_proc30) + int(
                rec.indicador_proc31) + int(rec.indicador_proc32) + int(rec.indicador_proc33) + int(
                rec.indicador_proc34) + int(rec.indicador_proc35) + int(rec.indicador_proc36) + int(
                rec.indicador_proc37)) / 12
            rec.prom_creativa = (int(rec.indicador_proc38) + int(rec.indicador_proc39) + int(
                rec.indicador_proc40) + int(
                rec.indicador_proc41)) / 4
            rec.promedio_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporalmov +
                                    rec.prom_corporal + rec.prom_creativa) / 6

    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de cantidad', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción de tipo lógico-Percepción',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Noción espacio-temporal', help='Mes cuando se identificó la alerta ',
                                       default='0')

    prom_cognitiva = fields.Integer(string='Dimension Cognitiva',
                                    help='Edad del contacto', stored=True)

    # DIMENSION CONUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Comunicación verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad–Expresión verbal', help='Mes cuando se identificó la alerta ',
                                       default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Oralidad-Lenguaje verbal-Gramática',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                       'Acercamiento al Lenguaje gráfico–Lenguaje escrito',
                                       help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lenguaje gráfico1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Lenguaje gráfico2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    prom_comunicativa = fields.Integer(string='Dimension Comunicativa',
                                       help='Edad del contacto', stored=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Seleccione valor', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Identidad', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Autonomía', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia–Toma de decisiones',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Convivencia', help='Mes cuando se identificó la alerta ', default='0')

    prom_socioafectiva = fields.Integer(string='Dimension Socio-Afectiva',
                                        help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial1', help='Seleccione valor', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial2',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial3',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Orientación temporal y espacial4',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Imagen corporal2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Concepto de cuerpo', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural-Tonicidad1', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Control Postural-Tonicidad2', help='Mes cuando se identificó la alerta ',
                                        default='0')

    prom_corporal = fields.Integer(string='Dimension Corporal',
                                   help='Edad del contacto', stored=True)

    # DIMENSION CORPORAL-MOVIMIENTO
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras1', help='Seleccione valor', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras3', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras4', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras5', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc31 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras6', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc32 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras7', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc33 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras8', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc34 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Locomotoras9', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc35 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación1', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc36 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación2', help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc37 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Manipulación3', help='Mes cuando se identificó la alerta ', default='0')

    prom_corporalmov = fields.Integer(string='Dimension Corporal-Movimiento',
                                      help='Edad del contacto', stored=True)

    # DIMENSION CREATIVA
    indicador_proc38 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc39 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Expresión-Creatividad', help='Mes cuando se identificó la alerta ',
                                        default='0')
    indicador_proc40 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Resolución de conflictos-Percepción',
                                        help='Mes cuando se identificó la alerta ', default='0')
    indicador_proc41 = fields.Selection([('0', 'NEI'), ('33', 'Inicia'), ('66', 'Avanza'), ('99', 'Logra')],
                                        'Sentido estético', help='Mes cuando se identificó la alerta ', default='0')

    prom_creativa = fields.Integer(string='Dimension Creativa',
                                   help='Edad del contacto', stored=True)
    promedio_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True)