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
import plotly.express as px
import plotly.offline
import pandas as pd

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
    ('33', 'LOGRA'),
    ('66', 'AVANZA'),
    ('100', 'LOGRA')
]
seleccion_periodico = [
    ('33', 'LOGRA'),
    ('66', 'AVANZA'),
    ('100', 'LOGRA')
]


class SegSonadores0(models.Model):
    _name = "conectu_ninos.seg_sonadores0"
    _description = "Registro Seguimiento periodico Nivel Soñadores 0-3"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores0')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores0'],
            'docs': self.env['conectu_ninos.seg_sonadores0'].browse(docids)
        }

    # calcula promedio de indicadores

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                  'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                  'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                  'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                  'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                  'indicador_proc26', 'indicador_proc27')
    def _calcula_cognitiva(self):
        for rec in self:
            if rec.periodo != 'Diagnostico':
                rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                    rec.indicador_proc3) + int(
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
                rec.prom_creativa = (int(rec.indicador_proc26) + int(rec.indicador_proc27)) / 2
                rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva +
                                    rec.prom_corporal + rec.prom_creativa) / 5
            else:
                rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                    rec.indicador_proc3) + int(
                    rec.indicador_proc4)) / 4
                rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                    rec.indicador_proc7) + int(rec.indicador_proc8)) / 4
                rec.prom_socioafectiva = (int(rec.indicador_proc9) + int(rec.indicador_proc10) + int(
                    rec.indicador_proc11) + int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                    rec.indicador_proc14)) / 6
                rec.prom_corporal = (int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                    rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                    rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                    rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) / 11
                rec.prom_creativa = (int(rec.indicador_proc26) + int(rec.indicador_proc27)) / 2
                rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva +
                                    rec.prom_corporal + rec.prom_creativa) / 5

    # DEFINE  CAMPOS DEL FORMULARIO
    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo', required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    estado_informe = fields.Selection([('Borrador', 'Borrador'), ('Publicado', 'Publicado')], 'Estado',
                                      default='Borrador')

    valores_diagnostico = fields.Selection(selection=seleccion_diagnostico, string='Valores Diagnostico')
    valores_periodico = fields.Selection(selection=seleccion_periodico, string='Valores Periodico')

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal, rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')


    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio General',
                                  help='Promedio General de Desarrollo', store=True, group_operator=False)

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Fija su atención en un sonido por lapsos de tiempo cortos'),
                                        ('66',
                                         'AVANZA: Intenta buscar con su mirada el lugar de donde proviene el sonido.'),
                                        ('100',
                                         'LOGRA: Dirige sus ojos y cabeza en la dirección de donde proviene un sonido.')],
                                       'Percepción auditiva (1)', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Dirige su atención hacia sonidos fuertes.'),
                                        ('66',
                                         'AVANZA: Reacciona a través de actos reflejos de forma espontánea ante sonidos fuertes.'),
                                        ('100',
                                         'LOGRA: Reacciona y se sobresalta ante sonidos fuertes (parpadeo, sobresalto, llanto).')],
                                       'Percepción auditiva (2)', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Percibe y discrimina sonidos y olores familiares que hay en su entorno más cercano.'),
                                        ('66',
                                         'AVANZA: Reacciona con su cuerpo a través de gestos y movimientos al percibir sonidos y olores cercanos.'),
                                        ('100',
                                         'LOGRA: Demuestra a través de los gestos del rostro y movimiento de brazos y piernas, el reconocimiento de los olores y sonidos familiares.')],
                                       'Percepción auditiva - olfativa', default='0')
    indicador_proc4 = fields.Selection(
        [('0', 'NEI'), ('33', 'INICIA: Concentra su mirada en un objeto ubicado frente a él.'),
         ('66', 'AVANZA: Sigue con su mirada el objeto o persona que se le presente.'),
         ('100', 'LOGRA: Intenta mover su cabeza hacia un objeto que llama su atención.')],
        'Percepción visual', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION COMUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Reconoce las situaciones que le generan agrado o desagrado, recurriendo a gritos o al llanto.'),
                                        ('66',
                                         'AVANZA: Se comunica a través del llanto, la fijación de la mirada (por breves instantes de tiempo) y la emisión de sonidos y pataleos.'),
                                        ('100',
                                         'LOGRA: Explora de manera constante los gestos que puede realizar con su rostro y los sonidos que puede emitir.')],
                                       'Expresión gestual', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Intenta dar respuesta, Inicialmente al diálogo de su madre por medio de gestos y sonidos.'),
                                        ('66',
                                         'AVANZA: Explora distintas reacciones gestuales y fonéticas para dar respuesta al diálogo del adulto.'),
                                        ('100',
                                         'LOGRA: Responde a la voz humana y es capaz de gorjear, gritar, sonreír y producir sonidos simples como “ga” y “gu”, “j”, “k”.')],
                                       'Expresión oral (1)', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Emite sonidos cortos y espontáneos al observar una persona u objeto que llama su atención.'),
                                        ('66', 'AVANZA: Intenta imitar los sonidos que le hacen los otros.'),
                                        ('100',
                                         'LOGRA: Balbucea y hace ruidos, explora y emite nuevos sonidos con su lengua y cuerdas vocales, a modo de relación con los adultos cercanos y a manera de juego cuando está solo.')],
                                       'Expresión oral (2)', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Explora diversidad de gestos y sonidos al estar en contacto con otras personas u objetos.'),
                                        ('66',
                                         'AVANZA: Distingue el sonido de su propio llanto como un medio para generar determinadas reacciones en los adultos que lo rodean.'),
                                        ('100',
                                         'LOGRA: Utiliza el llanto para comunicarse y transmitir sus necesidades y emociones.')],
                                       'Expresión emocional', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc9 = fields.Selection(
        [('0', 'NEI'), ('33', 'INICIA: Diferencia la presencia de su madre por su olor y voz.'),
         ('66',
          'AVANZA: Identifica paulatinamente distintas acciones y contactos visuales, físicos y verbales de su madre al tocarla y observarla.'),
         ('100', 'LOGRA: Reconoce a su madre respondiendo con una sonrisa.')],
        'Vínculo afectivo - Autorregulación (1)', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Muestra curiosidad e interés por los gestos y sonidos de las personas que lo rodean.'),
                                         ('66',
                                          'AVANZA: Intenta expresarse por medio de la emisión de sonidos y gestos al estar en contacto con adultos cercanos.'),
                                         ('100',
                                          'LOGRA: Responde con sonrisas como respuesta a la relación con los adultos cercanos.')],
                                        'Vínculo afectivo - Autorregulación (2)', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Explora de manera constante los objetos a su alrededor por medio de sus sentidos.'),
                                         ('66',
                                          'AVANZA: Diferencia objetos de personas que convocan su interés y le generan tranquilidad.'),
                                         ('100',
                                          'LOGRA: Desarrolla la capacidad de tranquilizarse él mismo con objetos que tenga a su alcance.')],
                                        'Vínculo afectivo - Autorregulación (3)', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Manifiesta a través de gritos, llantos, balbuceos diversas formas de expresión.'),
                                         ('66',
                                          'AVANZA: Reconoce en el llanto o la emisión de sonidos y en los gestos una forma de llamar la atención de otra persona.'),
                                         ('100',
                                          'LOGRA: Es capaz de pasar de un estado de llanto a un estado tranquilo, una vez satisfecha una necesidad.')],
                                        'Vínculo emocional (1)', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Realiza de forma involuntaria gestos con su rostro, como abrir y cerrar su boca de manera pausada.'),
                                         ('66',
                                          'AVANZA: Manifiesta reflejos faciales involuntarios al percibir algún estímulo sensorial.'),
                                         ('100', 'LOGRA: Sonríe como acción reflejo, durante el sueño.')],
                                        'Vínculo emocional (2)', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Constantemente observa con detenimiento los objetos que se le presentan de manera directa hacia su rostro como forma de reconocimiento y exploración.'),
                                         ('66',
                                          'AVANZA: Distingue los objetos o acciones de personas que le agradan, manteniendo la mirada fija en estos, intentando a su vez tener un contacto visual y táctil con los mismos por periodos de tiempo cortos.'),
                                         ('100',
                                          'LOGRA: Por espacios cortos mira con interés los rostros que se aproximan a su campo visual, reaccionando con gestos y gorjeos.')],
                                        'Exploración', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc15 = fields.Selection(
        [('0', 'NEI'), ('33', 'INICIA: Fija su mirada en un objeto o rostro que perciba al frente.'),
         ('66',
          'AVANZA: Es capaz de seguir un objeto con la mirada, intentando realizar leves movimientos con su cabeza para tener un mayor campo de visión.'),
         ('100',
          'LOGRA: Con el movimiento de los ojos, sigue el rostro humano u objetos que se encuentren en su campo visual (volteando la cabeza lentamente de lado a lado).')],
        'Orientación temporal  y espacial (1)', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Los actos reflejos permanecen durante las primeras semanas (como el de prensión y el de succión).'),
                                         ('66',
                                          'AVANZA: Realiza de manera más controlada sus movimientos involuntarios.'),
                                         ('100',
                                          'LOGRA: Sus movimientos son aún involuntarios, sin embargo las respuestas reflejas comienzan a desaparecer (ver anexo), existiendo mayor control de sus movimientos.')],
                                        'Orientación temporal  y espacial (2)', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Muestra interés por observar fijamente los gestos que realizan los adultos que se ubiquen frente de él.'),
                                         ('66',
                                          'AVANZA: Concentra su mirada en el rostro de las personas que están frente a él.'),
                                         ('100',
                                          'LOGRA: Se interesa por observar las características del rostro de las personas cercanas, fijando su atención de manera especial en los ojos y boca (sus movimientos y cualidades).')],
                                        'Actos reflejos (1)', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Mantiene su puño cerrado (acto reflejo de prensión) durante las primeras semanas como reflejo natural propio de su desarrollo.'),
                                         ('66', 'AVANZA: Gradualmente intenta abrir el puño de su mano.'),
                                         ('100',
                                          'LOGRA: Cuando un objeto roza las palmas de sus manos, éstas se cierran presionando fuertemente y sujetándolo unos diez segundos.')],
                                        'Actos reflejos (2)', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Por medio del sentido del gusto, explora y percibe la textura de sus manos al llevárselas a la boca, haciendo uso en ocasiones de su reflejo de succión.'),
                                         ('66',
                                          'AVANZA: Es capaz de levantar sus manos por medio de distintos movimientos espontáneos para así, Lograr llevarlas hacia el frente de su rostro y poder observarlas directamente.'),
                                         ('100',
                                          'LOGRA: Inicia el descubrimiento de sus manos, juega intentando seguirlas con la mirada, unirlas, separarlas y llevárselas a la boca.')],
                                        'Actos reflejos (3)', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Muestre interés al fijar su mirada en los rostros de las personas que se ubican frente a él.'),
                                         ('66',
                                          'AVANZA: Por medio de la observación constante de los otros, intenta hacer uso de sus propios gestos como forma de imitar y responder a las acciones de los otros, por ejemplo sacar la lengua o abrir y cerrar su boca.'),
                                         ('100',
                                          'LOGRA: Imita gestos y expresiones de rostros de personas cercanas a él.')],
                                        'Actos reflejos (4)', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Ubica sus manos en su boca como forma de percibir su cuerpo a través del uso de sus sentidos.'),
                                         ('66',
                                          'AVANZA: Agita sus manos de manera constante, también es capaz de abrir y cerrar sus manos explorando dicho movimiento al tocar su rostro o sus manos entre sí.'),
                                         ('100',
                                          'LOGRA: Empieza a descubrirse y reconocerse a sí mismo, a través del movimiento de sus manos.')],
                                        'Conciencia Corporal', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Al encontrarse en posición boca abajo, por unos instantes puede levantar su cabeza en una distancia muy corta de la superficie en que se encuentre. Aún no logra levantar su cabeza estando boca arriba.'),
                                         ('66',
                                          'AVANZA: Al estar boca arriba, intenta de forma espontánea levantar levemente su cabeza, especialmente cuando observa un objeto en movimiento que le llama la atención.'),
                                         ('100',
                                          'LOGRA: Tanto en posición boca abajo, como boca arriba, intenta levantar la cabeza por unos segundos.')],
                                        'Adquisición del tono muscular (1)', default='0')
    indicador_proc23 = fields.Selection(
        [('0', 'NEI'), ('33', 'INICIA: De forma inicial, solo levanta su cabeza al encontrarse boca abajo.'),
         ('66',
          'AVANZA: Al estar en una posición boca abajo, transitoriamente puede sostenerse sobre sus brazos para levantar la cabeza, en ocasiones es necesario apoyarlo para que gire su cuerpo hacia arriba.'),
         ('100', 'LOGRA: Acostado boca abajo gira hacia la posición boca arriba.')],
        'Adquisición del tono muscular (2)', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Acostado boca arriba o cuando lo toman en brazos, agita sus pies de manera repetitiva.'),
                                         ('66',
                                          'AVANZA: Cuando las plantas de sus pies perciben alguna superficie, de forma pausada y espontanea intenta realizar movimientos de marcha.'),
                                         ('100',
                                          'LOGRA: Presenta el reflejo de marcha, realiza movimientos que simulan caminar.')],
                                        'Locomotoras', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), (
    '33', 'INICIA: Mantiene su reflejo de prensión en las primeras semanas después de su nacimiento.'),
                                         ('66',
                                          'AVANZA: De manera paulatina abre poco a poco los puños de sus manos, sin embargo al percibir que alguien toca su palma, cierra la mano inmediatamente como forma de agarre.'),
                                         ('100',
                                          'LOGRA: Los puños los mantiene cerrados la mayor parte del tiempo. Cierra fuertemente la mano cuando un dedo acaricia su palma.')],
                                        'Reflejo de prensión', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

    # DIMENSION CREATIVA
    indicador_proc26 = fields.Selection(
        [('0', 'NEI'), ('33', 'INICIA: Busca el lugar donde se emite un sonido determinado por medio de su mirada.'),
         ('66',
          'AVANZA: Al escuchar un sonido realiza movimientos leves con su cabeza y cuerpo como estrategia más compleja para buscar el origen del mismo. Hace uso de sus manos para agitar y así experimentar distintos ritmos que le puede posibilitar un objeto.'),
         ('100',
          'LOGRA: A través de la observación y la escucha se interesa por experimentar el mundo del sonido y del movimiento.')],
        'Sensibilidad–Sentido estético', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33',
                                                        'INICIA: Por medio del tacto con sus manos, realiza un primer acercamiento a los objetos que rodean su mundo más cercano.'),
                                         ('66',
                                          'AVANZA: Involucra el movimiento de sus manos y rostro para explorar de forma más compleja distintos objetos, por ejemplo al agitarlo o llevárselos a la boca.'),
                                         ('100',
                                          'LOGRA: A través de la exploración y de los sentidos, comienza a buscar las posibilidades que un mismo objeto le proporciona.')],
                                        'Creatividad', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 28):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0' and indicador not in ['indicador_proc24', 'indicador_proc25']:
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_sonadores0'].search_count([('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegSonadores0, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 28):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0' and indicador not in ['indicador_proc24', 'indicador_proc25']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                        else:
                            if self[indicador] == '0' and indicador not in ['indicador_proc24', 'indicador_proc25']:
                                raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 28):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0' and indicador not in ['indicador_proc24', 'indicador_proc25']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                        else:
                            if self[indicador] == '0' and indicador not in ['indicador_proc24', 'indicador_proc25']:
                                raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegSonadores0, self).write(vals)

        return seg


class SegSonadores4(models.Model):
    _name = "conectu_ninos.seg_sonadores4"
    _description = "Registro Seguimiento periodico Nivel Soñadores 4-6"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores4')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores4'],
            'docs': self.env['conectu_ninos.seg_sonadores4'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                  'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                  'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                  'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                  'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                  'indicador_proc26', 'indicador_proc27', 'indicador_proc28')
    def _calcula_cognitiva(self):
        for rec in self:
            if rec.periodo == 'Diagnostico':
                rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                    rec.indicador_proc3) + int(
                    rec.indicador_proc4) + int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                    rec.indicador_proc7)) / 7
                rec.prom_comunicativa = (int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 2
                rec.prom_socioafectiva = (int(rec.indicador_proc10) + int(
                    rec.indicador_proc11)) / 2
                rec.prom_corporal = (int(rec.indicador_proc12) + int(rec.indicador_proc13) + int(
                    rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                    rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                    rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                    rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) / 14
                rec.prom_creativa = (int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                    rec.indicador_proc28)) / 3
                rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporal + rec.prom_creativa) / 5
            else:
                rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                    rec.indicador_proc3) + int(
                    rec.indicador_proc4) + int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                    rec.indicador_proc7)) / 7
                rec.prom_comunicativa = (int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 2
                rec.prom_socioafectiva = (int(rec.indicador_proc10) + int(
                    rec.indicador_proc11)) / 2
                rec.prom_corporal = (int(rec.indicador_proc13) + int(
                    rec.indicador_proc14) + int(rec.indicador_proc15) + int(rec.indicador_proc16) + int(
                    rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                    rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                    rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25)) / 13
                rec.prom_creativa = (int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                    rec.indicador_proc28)) / 3
                rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporal + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', required=True)
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                    required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce olores, sonidos e imágenes de personas y objetos familiares.'), ('66', 'AVANZA: Reacciona ante la presencia de personas cercanas a él por medio de gestos y movimientos corporales.'), ('100', 'LOGRA: Reconoce con mayor precisión personas cercanas a él (demostrándolo a través de sus gestos, risas, llanto o movimientos corporales).')], 'Memoria',
                                       default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce la voz de sus padres y adultos cercanos.'), ('66', 'AVANZA: Reacciona con leves movimientos de su cuerpo y gestos de agrado (sonrisa) o desagrado (fruncir el ceño) al escuchar la voz de personas desconocidas o conocidas.'), ('100', 'LOGRA: Reacciona con gestos y/o sonrisas en respuesta al dialogo del adulto; respondiendo a las tonalidades de las voces (suave, cálida o enojada).')],
                                       'Percepción Auditiva', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza movimientos como parpadear al observar un objeto que llama su atención.'), ('66', 'AVANZA: Tiene periodos cortos de observación de un objeto.'), ('100', 'LOGRA: Fija la mirada en un objeto de su interés.')],
                                       'Percepción Visual (1)', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reacciona con algunos gestos y movimientos de su cuerpo al escuchar un sonido.'), ('66', 'AVANZA: Intenta identificar el lugar de donde proviene un sonido a través del movimiento de su cabeza.'), ('100', 'LOGRA: Mira hacia el lugar de donde proviene un sonido.')],
                                       'Percepción Auditiva y Visual', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Fija su mirada en objetos que se le presenten en frente de su rostro, por ejemplo los de un móvil suspendido.'), ('66', 'AVANZA: Mueve su cabeza a la par del movimiento de un objeto o persona.'), ('100', 'LOGRA: Sigue con la mirada a personas u objetos que se mueven.')],
                                       'Percepción Visual (2)', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reacciona por medio de gestos y movimientos espontáneos con su cuerpo al escuchar una persona desconocida.'), ('66', 'AVANZA: Utiliza gestos como la sonrisa al percibir a su mamá o personas familiares y ante personas desconocidas recurre al llanto o movimientos específicos como poner sus manos más rígidas.'), ('100', 'LOGRA: Se tranquiliza o cambia los movimientos del cuerpo como reacción a la presencia de una persona.')],
                                       'Percepción sensorial', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Intenta alcanzar un objeto cercano a él, explorando las posibilidades que le ofrece este.'), ('66', 'AVANZA: Reconoce por medio de sus sentidos los efectos de un objeto al estar en contacto con el mismo de manera repetitiva. Por ejemplo al hacer uso de un sonajero.'), ('100', 'LOGRA: Tira un objeto para que el adulto lo recoja (empieza a reconocer la relación causa y efecto; por el sonido que produce, movimiento al caer o por la reacción del adulto).')],
                                       'Atención-Discriminación', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION COMUNICATIVA

    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora gestos, sonidos y fonemas espontáneos que le generan una sensación de familiaridad.'), ('66', 'AVANZA: Reconoce los gestos y tonos de voz de personas familiares, respondiendo con sus propios gestos y sonidos para tener un contacto más cercano.'), ('100', 'LOGRA: Mira con atención el rostro de quien le habla, respondiendo con sonrisa, gorjeo, balbuceo o con gestos.')],
                                       'Expresión gestual', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora e intenta de manera constante emitir diversos sonidos al estar en compañía de alguien.'), ('66', 'AVANZA: Al escuchar una persona cercana responde con la emisión de sonidos específicos, por ejemplo gritos o balbuceos.'), ('100', 'LOGRA: Responde con balbuceos o sonidos a las conversaciones de las personas más cercanas.')],
                                       'Expresión oral', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Emite gritos cuando una situación le genera emoción.'), ('66', 'AVANZA: Se expresa por medio de leves sonrisas cuando algo le genera agrado.'), ('100', 'LOGRA: Responde con sonrisas y carcajadas a juegos de personas cercanas.')],
                                        'Afectivo-Interpretación', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Distingue adultos cercanos, a través de acciones como caricias y cantos.'), ('66', 'AVANZA: Involucra gestos, emisión de sonidos y movimientos espontáneos al percibir la presencia cercana de alguien familiar.'), ('100', 'LOGRA: Identifica con mayor facilidad a las personas cercanas, manifestándolo a través del movimiento continuo de manos y piernas.')],
                                        'Socialización primaria', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora por medio de sus sentidos los distintos contactos y acciones que realizan los adultos que se encuentran a su alrededor.'), ('66', 'AVANZA: Percibe a través de las sensaciones que más le agradan o desagradan por medio del contacto con sus sentidos hacia el mundo que lo rodea.'), ('100', 'LOGRA: A través de los diferentes momentos cotidianos (alimentación, sueño, juego, cambio, etc.), empieza a familiarizarse con las diferentes transiciones y dinámicas de un día.')],
                                        'Orientación temporal  y espacial', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: En las primeras semanas lleva las manos hacia su boca como forma de exploración sensorial.'), ('66', 'AVANZA: Al lograr abrir de forma pausada los puños de sus manos, logra percibir con sus dedos una nueva forma de exploración de su rostro.'), ('100', 'LOGRA: Lleva sus manos a la cara y las reconoce a través de la exploración de su rostro.')],
                                        'Exploración táctil–Reflejos de agarre (1)', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Agita sus manos espontáneamente haciendo uso de sus brazos desde el codo, en ocasiones mantiene su puño cerrado.'), ('66', 'AVANZA: Explora y percibe las distintas formas en las que pueden poner sus manos en contacto, ya sea al tocarlas con sus dedos, las palmas de sus manos o al juntar los puños uno en frente del otro.'), ('100', 'LOGRA: Junta, separa y agita sus manos, repite esta acción demostrando la adquisición de esta destreza.')],
                                        'Exploración táctil–Reflejos de agarre (2)', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Intenta alcanzar con sus manos objetos que están cerca, de igual manera los que se encuentran suspendidos sobre él. Es capaz de llevar sus manos a la boca sin sostener algún objeto.'), ('66', 'AVANZA: Por medio del agarre de prensión, logra sostener y apretar con fuerza objetos de tamaño mediano con alguna de sus manos, agitándolo repetitivamente para luego iniciar a llevarlo a su boca.'), ('100', 'LOGRA: Toma un objeto lo agita, se lo lleva a la boca para conocerlo más a fondo.')],
                                        'Exploración táctil–Reflejos de agarre (3)', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Logra alcanzar objetos que se encuentran a alrededor, descubriendo distintas alternativas para hacer agarre de los mismos.'), ('66', 'AVANZA: Percibe con sus manos el efecto de un objeto al caer, intentando de manera repetitiva agarrarlo y soltarlo varias veces.'), ('100', 'LOGRA: Agarra y suelta involuntariamente los objetos.')],
                                        'Exploración táctil–Reflejos de agarre (4)', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Ubica sus manos en su boca como forma de percibir su cuerpo a través del uso de sus sentidos.'), ('66', 'AVANZA: Agita sus manos de manera constante, también es capaz de abrir y cerrar sus manos explorando dicho movimiento al tocar su rostro o sus manos entre sí.'), ('100', 'LOGRA: Empieza a descubrirse y reconocerse a sí mismo, a través del movimiento de sus manos.')],
                                        'Conciencia Corporal (1)', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Fija su mirada en el reflejo de su rostro en un espejo, intentando espontáneamente realizar determinados gestos, como sonreír o sacar su lengua.'), ('66', 'AVANZA: Toca el reflejo de sí mismo mientras realiza gestos, intentando explorar distintas formas de contacto con su imagen.'), ('100', 'LOGRA: Se asombra y mira fijamente su imagen, al verse reflejado en un espejo.')],
                                        'Conciencia Corporal (2)', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Al sostenerlo por sus manos, pone rígido su tronco y cabeza al momento de llevarla hacia arriba.'), ('66', 'AVANZA: Relaja su cabeza y tronco cuando se sienta con algún apoyo y al estar tomado de las manos.'), ('100', 'LOGRA: Cuando es sostenido por las manos, el niño intenta sentarse.')],
                                        'Tono Muscular (1)', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: De manera inicial solamente levanta la cabeza y el pecho por unos instantes sin el apoyo de sus brazos.'), ('66', 'AVANZA: Al realizar una leve flexión de sus brazos, percibe que puede utilizarlos como base para levantar más fácilmente su pecho y cabeza.'), ('100', 'LOGRA: Acostado boca abajo, se apoya en los antebrazos, curvando suavemente la espalda para levantar la cabeza.')],
                                        'Tono Muscular (2)', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Puede mover su cabeza de un lado a otro, estando acostado boca arriba o boca abajo.'), ('66', 'AVANZA: Estando boca abajo, hace uso del movimiento de su cabeza para intentar espontáneamente girar hacia arriba.'), ('100', 'LOGRA: Estando acostado de lado, puede girar hacia la posición boca arriba.')],
                                        'Tono Muscular (3)', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se muestra relajado al ubicarlo en una posición sentado, sin mantener su cuerpo rígido.'), ('66', 'AVANZA: Se recuesta con su espalda sobre un apoyo o al estar tomado de las manos, con el tiempo fortalece su fuerza postural al estar en esta posición.'), ('100', 'LOGRA: Puede sentarse con ayuda (con el apoyo de cojines), mantiene esta postura por períodos cortos de tiempo.')],
                                        'Tono Muscular (4)', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: De manera inicial, lleva sus brazos hacia algún objeto que esté cerca y que sea de su interés.'), ('66', 'AVANZA: Explora con sus manos las posibilidades que le permitan un mejor agarre de los objetos, haciendo uso de su fuerza para sostenerlo.'), ('100', 'LOGRA: Dirige sus manos hacia los objetos que llaman su interés agarrándolos con firmeza por un tiempo más prolongado.')],
                                        'Prensión (1)', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Dirige su mirada inicialmente hacia el objeto que convoca su interés, intentando hacer contacto con los mismos al estirar sus brazos.'), ('66', 'AVANZA: Estira sus brazos como forma de alcanzar y hacer un agarre de los objetos más cercanos a su cuerpo.'), ('100', 'LOGRA: Boca abajo, Coge los objetos que le atraen, levantando sus piernas a la vez.')],
                                        'Prensión (2)', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Muestra interés por explorar las posibilidades que le brinda un objeto haciendo uso de todos sus sentidos'), ('66', 'AVANZA: Fortalece cada vez más sus agarres al pasar un objeto de una mano a otra.'), ('100', 'LOGRA: Agarra los objetos y los traslada de un lugar a otro.')],
                                        'Prensión (3)', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

    # DIMENSION CREATIVA
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: A través de la observación logra imitar los gestos que realizan los adultos más cercanos a su entorno.'), ('66', 'AVANZA: Al percibir determinadas necesidades que tiene, por medio de la expresión de gestos y sonidos convoca la atención del adulto.'), ('100', 'LOGRA: Utiliza distintos modos para expresar sus emociones (gesto, llanto, risa, balbuceo), estableciendo nuevas relaciones con los adultos que lo rodean.')],
                                        'Expresión', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora y distingue distintos materiales que se encuentran en su mundo más cercano y que convocan su atención.'), ('66', 'AVANZA: Reconoce de forma paulatina y repetitivamente las acciones que puede realizar con un objeto, encontrando los efectos en el mismo, por ejemplo al agitar un sonajero reconoce que puede generar un sonido.'), ('100', 'LOGRA: Resuelve problemas valiéndose de la experimentación, ensayo y error.')],
                                        'Exploración de objetos–Creatividad', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: De manera espontánea, explora las diversas posibilidades de uso que le brinda un objeto.'), ('66', 'AVANZA: Por medio de sus sentidos percibe y discrimina las distintas acciones que puede realizar al estar en contacto con un objeto. Por ejemplo al agarrarlo, dejarlo caer, agitarlo, entre otras.'), ('100', 'LOGRA: Explora diversos materiales y elementos con diferentes características.')],
                                        'Sensibilidad', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 29):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0' and indicador not in ['indicador_proc12']:
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_sonadores4'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegSonadores4, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 29):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0' and indicador not in ['indicador_proc12']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0' and indicador not in ['indicador_proc12']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 29):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0' and indicador not in ['indicador_proc12']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0' and indicador not in ['indicador_proc12']:
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))

        seg = super(SegSonadores4, self).write(vals)

        return seg


class SegSonadores7(models.Model):
    _name = "conectu_ninos.seg_sonadores7"
    _description = "Registro Seguimiento periodico Nivel Soñadores 7-12"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_sonadores7')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_sonadores7'],
            'docs': self.env['conectu_ninos.seg_sonadores7'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                  'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                  'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                  'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                  'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                  'indicador_proc26', 'indicador_proc27', 'indicador_proc28', 'indicador_proc29', 'indicador_proc30')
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
            rec.prom_corporal = (int(rec.indicador_proc17) + int(rec.indicador_proc18) + int(rec.indicador_proc19) + int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25) +
                    int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(rec.indicador_proc28)) / 12
            rec.prom_creativa = (int(rec.indicador_proc29) + int(rec.indicador_proc30)) / 2
            rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva + rec.prom_corporal
                                + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'),
         ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo ', required=True)
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                    required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Percibe con su cuerpo y sus sentidos las posibilidades de uso que le ofrece un objeto.'), ('66', 'AVANZA: Realiza de forma repetitiva acciones con uno o más objetos como medio de exploración de los mismos.'), ('100', 'LOGRA: Explora con más detenimiento y concentración las características y uso de los objetos (por ejemplo: el sonido que produce, el rebote que genera un objeto al caer, la forma, el uso que le puede dar, para apilar, llenar, entre otros).')],
                                       'Percepción', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce de forma paulatina los objetos que más llaman su atención, ya sea por su forma, color, textura, entre otros.'), ('66', 'AVANZA: Observa con mayor detenimiento las reacciones de las otras personas al manipular un objeto.'), ('100', 'LOGRA: Se interesa por realizar juegos repetitivos que practica de forma intencional, buscando diferentes formas de realizarlos (por ejemplo: tirar un objeto para que se lo recojan, esconderse debajo de una cobija para que lo encuentren, golpear un objeto contra otro, etc).')],
                                       'Relación con el entorno–Experimentación', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Relaciona el uso de un objeto con otro, explorándolos por medio de distintas acciones.'), ('66', 'AVANZA: De manera repetitiva realiza las mismas acciones con dos objetos, reconociendo poco a poco que al observarlos puede encontrarlos en la posición que los dejó.'), ('100', 'LOGRA: Esconde y busca objetos de manera intencional (comenzando a desarrollar la noción de permanencia de los objetos de su entorno).')],
                                       'Noción de permanencia–Relación con el entorno', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva',
                                    help='Cognitiva', group_operator=False, store=True)

    # DIMENSION COMUNICATIVA
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Muestra interés por escuchar las palabras que le mencionan frecuentemente.'), ('66', 'AVANZA: Al escuchar, busca distintas estrategias para intentar vocalizar las palabras que más le llaman la atención.'), ('100', 'LOGRA: Repite sonidos y sílabas que hacen otros (ma, pa, ta, entre otros).')],
                                       'Lenguaje verbal', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora diversidad de sonidos al escucharlos de manera constante, percibiendo cuales son de su interés.'), ('66', 'AVANZA: Al escuchar alguno de los sonidos que llaman su atención, emite sus sonidos al intentar entonarlos.'), ('100', 'LOGRA: Imita la entonación de voz de los adultos cercanos y sonidos de su medio ambiente (por ejemplo, el de los animales: ladrido, maullido, aves; vehículos: carro, moto; el sonido del golpe de un tambor, etc).')],
                                       'Desarrollo fonético-Entonación (1)', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Intenta vocalizar las palabras que más le interesan por medio de balbuceos.'), ('66', 'AVANZA: Amplia de manera paulatina balbuceos relacionados con las palabras que más le mencionan en su entorno, como medio de expresar algo que desea.'), ('100', 'LOGRA: Incorpora a sus balbuceos nuevos elementos (diferentes entonaciones y timbres en la voz).')],
                                       'Desarrollo fonético-Entonación (2)', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Menciona espontáneamente silabas de elementos que llaman su atención.'), ('66', 'AVANZA: Vocaliza repetitivamente las silabas que ya puede emitir. (pa-pa-pa, te-te-te).'), ('100', 'LOGRA: Combina dos sílabas distintas en sus intentos de hablar.')],
                                       'Vocalización–Desarrollo fonético', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora distintas entonaciones en momentos específicos. Así mismo explora los movimientos de su rostro.'), ('66', 'AVANZA: Reconoce las silabas que puede vocalizar cuando una situación es de su agrado o disgusto, articulando la entonación de sonidos al subir o bajar el tono de su voz.'), ('100', 'LOGRA: Expresa claramente sentimientos de aprobación y/o rechazo ante objetos y personas mediante su expresión facial y corporal.')],
                                       'Expresión gestual', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce que la emisión de sonidos le permite llamar la atención de las otras personas que se encuentran a su alrededor.'), ('66', 'AVANZA: Intenta vocalizar balbuceos y silabas al momento de tener la intención de expresarse hacia los otros. A su vez, amplía su lenguaje al incorporar gestos y movimientos con las partes de su cuerpo.'), ('100', 'LOGRA: Hace juego con sílabas y entabla pequeños diálogos que apoya con expresiones corporales, comunicándose con sus pares, con adultos o con los elementos que encuentra a su alrededor, aumentando sus gorjeos y balbuceos.')],
                                       'Vocalización–Expresión gestual y corporal', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Emite sonidos al señalar algo que le llama la atención.'), ('66', 'AVANZA: Incorpora silabas relacionadas con la persona o el objeto que desea o que está señalando.'), ('100', 'LOGRA: Emplea palabras cortas para nombrar y señalar objetos y personas.')],
                                        'Vocalización', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa',
                                       help='Comunicativa', group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora su espacio y su entorno descubriendo cuales son los objetos de su interés.'), ('66', 'AVANZA: Por medio del contacto físico, se relaciona con los otros al compartir un objeto que le llama la atención. De igual manera al expresar una emoción.'), ('100', 'LOGRA: Comienza a realizar juegos, iniciándolos en forma individual y posteriormente en compañía de otros adultos o compañeros.')],
                                        'Convivencia', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Disfruta de la compañía de algunos adultos y pares, al sentirse seguro al lado de ellos.'), ('66', 'AVANZA: Manifiesta sus estados de ánimo por medio de sonidos y gestos, buscando la atención de las personas que se encuentran a su alrededor.'), ('100', 'LOGRA: Muestra con frecuencia afecto a las personas que se encuentran a su alrededor.')],
                                        'Afectividad–Construcción de vínculos afectivos', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Por medio de sus sentidos, explora las particularidades de las personas y elementos más cercanos.'), ('66', 'AVANZA: Muestra curiosidad por estar en contacto con los elementos y personas que más llaman su interés.'), ('100', 'LOGRA: Tiene mayor preferencia en objetos o elementos particulares como el rostro de las personas familiares para él, algunos colores, sonidos, formas y tamaños.')],
                                        'Reconocimiento del entorno–Construcción de la realidad', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por explorar el espacio que lo rodea manifestando una necesidad de sentirse acompañado.'), ('66', 'AVANZA: Evidencia que puede explorar y recorrer un espacio sin la necesidad de tener a su lado a una persona cercana, alejándose un poco de esta, siempre y cuando esté presente en el mismo lugar.'), ('100', 'LOGRA: Continúa estableciendo independencia del adulto, realizando exploraciones de su interés.')],
                                        'Autonomía', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se explora a sí mismo al intentar expresar sonidos o gestos acordes a su estado de ánimo y momentos que le generan gusto o desagrado.'), ('66', 'AVANZA: Reconoce de manera paulatina que las reacciones de otros son distintas a las de sí mismo, expresándose verbal y gestualmente de acuerdo a una situación en específico.'), ('100', 'LOGRA: Identifica en otro y en sí mismo sentimientos y estados de ánimo, expresándolo a través de sus gestos. (Por ejemplo a través del tono de voz y gestos del adulto, identifica cuando está de malhumor, alegre o triste).')],
                                        'Identidad–Relación con los otros', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza lectura de su entorno más cercano por medio de la observación y la escucha.'), ('66', 'AVANZA: Identifica las acciones y actitudes que observa con mayor frecuencia de las personas que lo rodean, intentando por medio de su lenguaje verbal y corporal repetirlas de manera constante.'), ('100', 'LOGRA: Reconoce e imita ciertas prácticas sociales como: saludar, despedirse, entre otros.')],
                                        'Convivencia', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva',
                                        help='Socio-Afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora las distintas posibilidades de movimiento que le ofrece su cuerpo con relación a un espacio determinado.'), ('66', 'AVANZA: Reconoce y hace uso de los movimientos y posiciones que más se le facilitan para desplazarse, adquiriendo así una mayor habilidad al movilizarse en espacios específicos.'), ('100', 'LOGRA: Inicia el desplazamiento mediante el arrastre, adquiriendo mayor destreza de su cuerpo para comenzar el proceso de gateo.')],
                                        'Orientación temporal  y espacial Relación con el espacio', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Por medio de movimientos progresivos explora su cuerpo sobre distintas superficies para ejecutar acciones como rodar, balancearse o arrastrarse.'), ('66', 'AVANZA: Realiza las posiciones que más se le facilitan, adquiriendo una mayor estabilidad y fuerza tónica para realizar nuevos movimientos con su cuerpo. Por ejemplo al apoyar las palmas de sus manos en el suelo para levantar su tronco y su cabeza.'), ('100', 'LOGRA: Descubre nuevas posturas y movimientos como: levantar con firmeza la cabeza y el tórax, girar y voltear.')],
                                        'Imagen corporal (1)', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Constantemente observa y muestra interés por los gestos y movimientos que realizan los adultos más cercanos.'), ('66', 'AVANZA: Explora de forma reiterativa los movimientos y los gestos que puede hacer por sí mismo, intentando imitar los que son más significativos para él.'), ('100', 'LOGRA: Imita ciertos movimientos o gestos de los adultos como el palmear, cerrar los ojos y abrirlos inmediatamente, corresponder a la sonrisa del adulto, entre otros.')],
                                        'Imagen corporal (2)', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora los movimientos de sus extremidades y cabeza de manera espontánea.'), ('66', 'AVANZA: Fortalece sus movimientos buscando el contacto y agarre de los objetos de entorno.'), ('100', 'LOGRA: Realiza movimientos fuertes con todo su cuerpo, especialmente con los brazos, piernas y cabeza, como forma de exploración y comunicación.')],
                                        'Conciencia corporal (1)', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por buscar alternativas con su cuerpo para alcanzar objetos que llaman su atención.'), ('66', 'AVANZA: Recurre a distintas estrategias que le permiten alcanzar objetos que estén cerca o lejos, reconociendo a estos como medio que le posibilita un contacto con los otros.'), ('100', 'LOGRA: Realiza juegos y se relaciona entregando objetos a las personas que están a su alrededor.')],
                                        'Conciencia corporal (2)', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca las distintas posibilidades que le brinda su cuerpo para intentar sentarse, por ejemplo al rodar de un lado a otro o ubicar sus manos sobre alguna superficie.'), ('66', 'AVANZA: Reconoce los movimientos que le facilitan llegar a tener una posición sedente, adquiriendo mayor habilidad en sus posturas corporales para llegar a dicho propósito.'), ('100', 'LOGRA: Se mantiene sentado sin ayuda de personas u objetos (alrededor de los 8 meses).')],
                                        'Control Postural (1)', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Muestra mayor confianza para intentar pararse ya sea buscando un apoyo o por sí solo.'), ('66', 'AVANZA: Ya no cae al suelo en reiteradas ocasiones, logrando mayor estabilidad al apoyarse de alguien o algo, intentando quedarse de pie por un tiempo más prolongado.'), ('100', 'LOGRA: Tiene mayor control de su postura corporal al pararse con apoyo de una persona u objeto.')],
                                        'Control Postural (2)', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal',
                                   help='Corporal', group_operator=False, store=True)
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Ubica sus manos en el suelo como forma de apoyo del peso de su cuerpo.'), ('66', 'AVANZA: Explora de distintas maneras la forma de alternar sus brazos y pies por medio del ensayo y error.'), ('100', 'LOGRA: Realiza desplazamientos por medio del gateo siendo más preciso y coordinado (alternando manos y pies).')],
                                        'Locomotor Motricidad gruesa (1)', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora distintas estrategias con su cuerpo que le permitan apoyarse de distintas maneras.'), ('66', 'AVANZA: Reconoce cuales son los objetos y las posturas corporales que le permiten ponerse en pie con mayor facilidad.'), ('100', 'LOGRA: Utiliza el apoyo de un objeto o adulto para ponerse en pie, desplazándose tomado de la mano.')],
                                        'Locomotor Motricidad gruesa (2)', default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por explorar objetos al manipularlos desde distintas posturas corporales, ya sea sentado, gateando, acostado, entre otros.'), ('66', 'AVANZA: Descubre las distintas acciones que puede realizar con su cuerpo al estar en contacto con un objeto, por ejemplo al agarrarlo, soltarlo, dejarlo caer desde diferentes alturas, etc.'), ('100', 'LOGRA: Manipula objetos con facilidad (por ejemplo insertándolos en otros más grandes, cambiándolos de lugar, lanzándolos a cortas distancias, reemplazándolos, apilándolos, etc).')],
                                        'Manipulación Motricidad fina (1)', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Utiliza la totalidad de los dedos de cada mano para realizar el agarre de objetos de tamaño pequeño.'), ('66', 'AVANZA: Explora de forma constante con sus dedos pulgar e índice, la forma de agarrar y soltar objetos pequeños, además de pasarlos de una mano a otra.'), ('100', 'LOGRA: Comienza a utilizar la coordinación entre el dedo índice y pulgar (usualmente llamada pinza), para realizar diferentes acciones que ameritan movimientos de precisión (como coger partes de su cara, alimentos, objetos, entre otros).')],
                                        'Manipulación Motricidad fina (2)', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca los objetos más cercanos reconociendo cuales se le facilita alcanzar con la totalidad de su mano.'), ('66', 'AVANZA: Fortalece el agarre de sus manos haciendo uso de la totalidad de sus dedos de manera progresiva.'), ('100', 'LOGRA: Puede sostener diferentes objetos en las dos manos, pasándolos de una mano a otra, soltándolos y agarrándolos de forma voluntaria.')],
                                        'Manipulación Motricidad fina (3)', default='0')

    # DIMENSION CREATIVA
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora sus propios sonidos y gestos como medio para comunicarse con los otros.'), ('66', 'AVANZA: Reconoce determinados gestos y sonidos que llaman la atención de las personas que lo rodean en un momento determinado. Hace uso de objetos de su entorno para establecer relaciones con los otros.'), ('100', 'LOGRA: Descubre diferentes formas de comunicarse con sus pares y adultos, estableciendo relaciones según la familiaridad, intereses y gustos.')],
                                        'Expresión', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora las distintas posibilidades de uso que le brinda un objeto y las reacciones de las personas a su alrededor.'), ('66', 'AVANZA: Por medio de la observación y la repetición, reconoce de forma paulatina las acciones que le permiten resolver una determinada situación.'), ('100', 'LOGRA: Crea estrategias que le permiten resolver situaciones sencillas para lograr un fin determinado.')],
                                        'Sensibilidad-Percepción', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa',
                                   help='Creativa', group_operator=False, store=True)
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', store=True, group_operator=False)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 31):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0':
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_sonadores7'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegSonadores7, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 31):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 31):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegSonadores7, self).write(vals)

        return seg


class SegCaminadores(models.Model):
    _name = "conectu_ninos.seg_caminadores"
    _description = "Registro Seguimiento periodico Nivel Caminadores"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_caminadores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_caminadores'],
            'docs': self.env['conectu_ninos.seg_caminadores'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                  'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                  'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                  'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                  'indicador_proc21', 'indicador_proc22', 'indicador_proc23')
    def _calcula_cognitiva(self):
        for rec in self:
            rec.prom_cognitiva = (int(rec.indicador_proc1) + int(rec.indicador_proc2) + int(
                rec.indicador_proc3) + int(rec.indicador_proc4)) / 4
            rec.prom_comunicativa = (int(rec.indicador_proc5) + int(rec.indicador_proc6) + int(
                rec.indicador_proc7) + int(rec.indicador_proc8) + int(rec.indicador_proc9)) / 5
            rec.prom_socioafectiva = (int(rec.indicador_proc10) + int(
                rec.indicador_proc11) + int(rec.indicador_proc12) + int(rec.indicador_proc13)) / 4
            rec.prom_corporal = (int(rec.indicador_proc14) + int(rec.indicador_proc15) + int(
                rec.indicador_proc16) + int(rec.indicador_proc17) + int(rec.indicador_proc18)
                                 + int(rec.indicador_proc19)) / 6
            rec.prom_creativa = (int(
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(
                rec.indicador_proc23)) / 4
            rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva
                                + rec.prom_corporal + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo', required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Inicia la asociación de las personas cercanas que componen su familia a través de fotografías y paneles.'), ('66', 'AVANZA: Realiza comparaciones entre objetos e imágenes de su contexto inmediato y que llaman su atención, a través de procesos de causa y efecto (observa la pelota que rueda más rápido que un carrito).'), ('100', 'LOGRA: Se interesa por libros y por imágenes que representen elementos de la realidad (figuras de adultos, niños, animales, objetos, entre otros).')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica que los objetos y las personas tienen noción de permanencia. (Se emociona al ver o sentir que aparece o desaparece un objeto o persona).'), ('66', 'AVANZA: Ubica objetos y / o personas de su entorno inmediato señalándolos.'), ('100', 'LOGRA: Explora y reconoce materiales, objetos e imágenes de personas que se encuentran a su alrededor a través de sonidos y texturas, logrando desplazarlos de un lugar a otro.')],
                                       'Comparación de Objetos y Noción de permanencia', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica a las personas que se encuentran cerca de su entorno su voz, nombre, rol y/o cercanía.'), ('66', 'AVANZA: Reconoce objetos y materiales que le agradan o desagradan por medio de su textura, color y sonido.'), ('100', 'LOGRA: Hace comparaciones entre sus objetos y los de sus compañeros (de forma, tamaño, color, nombre, sonido, entre otros).')],
                                       'Noción de tipo lógico-Percepción', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Inicia sus recorridos y exploración del entorno inmediato a través de sus intereses y/ o gustos.'), ('66', 'AVANZA: Identifica los diferentes momentos cotidianos del día (alimentación, cambio de ropa, pañal, entre otros), desenvolviéndose de una manera más tranquila.'), ('100', 'LOGRA: A partir de la exploración y juegos en su entorno, resuelve problemas sencillos que se le presenten, como atravesar obstáculos, sacar y meter objetos, destapar y tapar, etc.')],
                                       'Noción espacio-temporal', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva',
                                    help='Cognitiva', store=True, group_operator=False)

    # DIMENSION COMUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza sonidos junto a pronunciaciones parecidas a palabras que sean utilizadas cotidianamente en su contexto.'), ('66', 'AVANZA: Se interesa por la creación de sonidos con objetos e instrumentos musicales relacionándolas con sus canciones favoritas.'), ('100', 'LOGRA: Realiza sonidos de palabras con características específicas como, cortar la palabra al pronunciarla (avión – “vión”), cambio de consonantes (tapa –“papa”).')],
                                       'Oralidad', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Comunica sus estados de ánimo a través de sus expresiones gestuales.'), ('66', 'AVANZA: Se relaciona con sus compañeros por medio de la expresión verbal y corporal.'), ('100', 'LOGRA: Aumenta sus diálogos e introduce nuevas palabras a su vocabulario.')],
                                       'Oralidad–Comunicación verbal', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica expresiones verbales de sí mismo y de otros a través del tono de la voz, que denotan expresiones de sorpresa, mal genio, alegría, tristeza, entre otras.'), ('66', 'AVANZA: Reconoce y utiliza entre tres a cuatro palabras relacionadas con su cotidianidad en una pequeña conversación.'), ('100', 'LOGRA: Hace pequeñas conversaciones con las personas cercanas, a través de juego de preguntas y respuestas como si y no.')],
                                       'Oralidad–Expresión verbal', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Siente curiosidad por los sonidos que va descubriendo de su entorno, asociándolos con situaciones que ha vivido, con objetos o lugares que frecuenta.'), ('66', 'AVANZA: Hace preguntas sencillas a partir del interés por objetos, lecturas o situaciones que se presentan a diario.'), ('100', 'LOGRA: Asocia palabras con elementos propios de su contexto (objetos, personas, lugares, etc.)')],
                                       'Oralidad-Lenguaje verbal-Gramática', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Utiliza los movimientos y partes de su cuerpo como sus manos y pies para realizar pequeñas intervenciones en el espacio dejando huellas y utilizando diferentes herramientas (telas, arena, palos, etc).'), ('66', 'AVANZA: Realiza trazos desordenados, garabateos, manchas, y líneas como señales con sentido en diferentes superficies.'), ('100', 'LOGRA: Realiza lectura de imágenes y las relaciona con su contexto (sus juegos, objetos, familia, lugares, etc.)')],
                                       'Acercamiento al Lenguaje gráfico–Lenguaje escrito–Lenguaje gráfico',
                                       help='Seleccione valor', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa',
                                       help='Comunicativa', store=True, group_operator=False)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se relaciona de manera tranquila con sus pares y adultos, a través de juegos y canciones.'), ('66', 'AVANZA: Sus demostraciones de afecto con las personas cercanas son más notorias.'), ('100', 'LOGRA: Realiza juegos cortos en compañía de sus pares y adultos (juego paralelo).')],
                                        'Convivencia', help='Seleccione valor', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora su cuerpo a través de sus sentidos, deteniéndose en algunas como rostro, manos y pies.'), ('66', 'AVANZA: Realiza juegos ante el espejo, reconociendo ciertas partes de su rostro y movimientos de su cuerpo.'), ('100', 'LOGRA: Realiza imitaciones de gestos, palabras, movimientos que ha observado en familiares, pares o maestros.')],
                                        'Identidad', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica momentos cotidianos del día, los menciona y participa de manera entusiasmada.'), ('66', 'AVANZA: Asume ciertas formas de independencia del adulto, logrando reflejar sus intereses a partir de su desplazamiento y exploración. (ir a ciertos lugares, coger y explorar los objetos que le gustan, demostrar rechazo por los que no le gustan, etc.).'), ('100', 'LOGRA: Crea juegos que involucran a otras personas, reconociendo que en las acciones que realiza obtiene respuestas o reacciones inmediatas de ellos.')],
                                        'Autonomía', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Expresa situaciones que le agradan o no, utilizando su comunicación verbal y no verbal.'), ('66', 'AVANZA: Recorre, explora el espacio y entorno inmediato escogiendo los lugares, objetos y/o materiales donde quiere jugar.'), ('100', 'LOGRA: Afirma y/o niega al momento de preguntarle ante situaciones, lugares, personas, objetos, que se conectan con sus intereses y gustos.')],
                                        'Convivencia–Toma de decisiones', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva',
                                        help='Socio-Afectiva', store=True, group_operator=False)

    # DIMENSION CORPORAL
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora los espacios de pie, apoyándose de los objetos que encuentra a su alrededor.'), ('66', 'AVANZA: Sube y baja escalones de uno en uno y/o apoyado de alguien.'), ('100', 'LOGRA: En la exploración de su espacio ha logrado adquirir destreza para trepar a distancias cortas del suelo.')],
                                        'Orientación temporal y espacial', help='Seleccione valor', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca diferentes maneras para expresar sus sentimientos a través de gestos faciales y corporales.'), ('66', 'AVANZA: Imita movimientos de los adultos que involucran la totalidad de su cuerpo como bailar y saltar.'), ('100', 'LOGRA: Se identifica en fotografías, y mediante el juego con el espejo.')],
                                        'Imagen corporal', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Señala las partes del cuerpo en sí mismo y las identifica en las demás personas, en los muñecos y animales.'), ('66', 'AVANZA: Realiza movimientos que involucran balanceos, giros y estiramientos.'), ('100', 'LOGRA: Encuentra otras posibilidades que le ofrece su cuerpo, como aferrar, apretar, soltar y dar palmadas.')],
                                        'Concepto de cuerpo', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Utiliza diferentes objetos que le puedan brindar soporte para poder caminar.'), ('66', 'AVANZA: Realiza diversas posiciones como levantarse, agacharse, sentarse, entre otras, mostrando mayor control de su postura corporal.'), ('100', 'LOGRA: Es independiente en la marcha y carrera, logrando sostenerse por sí mismo y tener mayor equilibrio.')],
                                        'Control Postural-Tonicidad', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal',
                                   help='Corporal', store=True, group_operator=False)

    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza movimientos corporales de arrastre y de deslizamiento.'), ('66', 'AVANZA: Demuestra más equilibrio y dominio de su cuerpo, adquiriendo mayor destreza para: Caminar sin apoyo, correr, Impulsarse para saltar.'), ('100', 'LOGRA: Controla diferentes movimientos de su cuerpo y se desplaza en diferentes direcciones, utilizando diferentes estrategias para arrastre, subir y bajar, entrar y salir, entre otros.')],
                                        'Locomotoras', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Inserta con mayor precisión objetos pequeños en otros más grandes.'), ('66', 'AVANZA:  Inicia el agarre de los objetos a través de la coordinación entre el dedo índice y el dedo pulgar (usualmente llamada pinza) para manipular objetos pequeños (por ejemplo cuando lleva los alimentos a la boca, pasa hojas de un libro, entre otros).'), ('100', 'LOGRA: Hace agarre completo (por ejemplo cuando manipula un vaso logra sostenerlo con las dos manos, al lanzar un balón, y construye torres de dos o más cubos y arma figuras o formas con diversos materiales.')],
                                        'Manipulación', default='0')

    # DIMENSION CREATIVA
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se expresa a través del lenguaje artístico como la música, el baile, la mímica y la expresión plástica.'), ('66', 'AVANZA: Realiza juegos en donde involucra y expresa a través de elementos de su cotidianidad.'), ('100', 'LOGRA: Representa situaciones y personajes imaginarios, relacionándolos con elementos reales, involucrándolos en sus juegos y diálogos.')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Le agrada experimentar diferentes sensaciones como untarse y mojarse, entre otras, expresando sus emociones a sus pares y adultos.'), ('66', 'AVANZA: Utiliza los objetos y materiales que encuentra en su entorno, dándoles diferentes usos y significados de acuerdo a sus exploraciones.'), ('100', 'LOGRA: Manipula diferentes materiales, transformando objetos y creando con ellos nuevas formas de juego.')],
                                        'Expresión-Creatividad', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica situaciones que implican riesgo para sí mismo.'), ('66', 'AVANZA: Manifiesta su intención de resolver conflictos a través del contacto físico y/o llegando a acuerdos.'), ('100', 'LOGRA: Participa de los acuerdos realizados en el aula a través de expresiones de afirmación y/o negación.')],
                                        'Resolución de conflictos-Percepción', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: A través de sus sentidos reconoce diferentes aromas, sensaciones, olores y sabores, comparándolos con otros que ha encontrado en su entorno.'), ('66', 'AVANZA: Realiza exploraciones detalladas de momentos, objetos y personas, reconociendo en ellos características que le agradan desde expresiones verbales y no verbales.'), ('100', 'LOGRA: Manifiesta curiosidad y se sorprende con manifestaciones artísticas y desde la exploración de su entorno al observar, sentir y escuchar elementos que incorporan en su cotidianidad.')],
                                        'Sentido estético', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa',
                                   help='Creativa', store=True, group_operator=False)
    prom_general = fields.Float(compute="_calcula_cognitiva", string='Promedio general', group_operator=False,
                                store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 24):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0':
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_caminadores'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegCaminadores, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 24):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 24):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegCaminadores, self).write(vals)

        return seg


class SegExploradores(models.Model):
    _name = "conectu_ninos.seg_exploradores"
    _description = "Registro Seguimiento periodico Nivel Exploradores"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_exploradores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_exploradores'],
            'docs': self.env['conectu_ninos.seg_exploradores'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                 'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                 'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                 'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                 'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                 'indicador_proc26', 'indicador_proc27', 'indicador_proc28', 'indicador_proc29', 'indicador_proc30',
                 'indicador_proc31', 'indicador_proc32', 'indicador_proc33', 'indicador_proc34', 'indicador_proc35',
                 'indicador_proc36', 'indicador_proc37', 'indicador_proc38', 'indicador_proc39', 'indicador_proc40',
                 'indicador_proc41')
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
                rec.indicador_proc23) + int(rec.indicador_proc24) + int(rec.indicador_proc25) + int(rec.indicador_proc26) + int(rec.indicador_proc27) + int(
                rec.indicador_proc28) + int(rec.indicador_proc29) + int(
                rec.indicador_proc30) + int(rec.indicador_proc31) + int(
                rec.indicador_proc32) + int(rec.indicador_proc33) + int(
                rec.indicador_proc34) + int(rec.indicador_proc35) + int(
                rec.indicador_proc36) + int(rec.indicador_proc37)) / 21
            rec.prom_creativa = (int(rec.indicador_proc38) + int(rec.indicador_proc39) + int(
                rec.indicador_proc40) + int(rec.indicador_proc41)) / 4
            rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporal + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo', required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce las características de los objetos por medio de sus sentidos.'), ('66', 'AVANZA: Encuentra similitudes y diferencias en los objetos.'), ('100', 'LOGRA: Compara objetos teniendo en cuenta características como forma, color, tamaño, textura, entre otros.')],
                                       'Asociación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica las características de los objetos.'), ('66', 'AVANZA: Reconoce diferencias y cambios en los objetos de su entorno.'), ('100', 'LOGRA: Hace comparaciones con los objetos, nombrando diferencias de cantidad, tamaño y espacio (por ejemplo, mucho-poco, grande-pequeño, dentro-fuera, entre otros.')],
                                       'Noción de cantidad', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre las distintas posibilidades de exploración que le puede dar un objeto por medio del ensayo y error.'), ('66', 'AVANZA: Explora las características de objetos distintos, reconociendo sus diferencias y semejanzas para dar solución a un problema.'), ('100', 'LOGRA: Resuelve con mayor lógica problemas más complejos como: sacar e introducir objetos de otros, trasvasar, envasar materiales y sustancias en recipientes de diferentes tamaños, entre otros.')],
                                       'Noción de tipo lógico-Percepción', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Menciona palabras relacionadas con nociones de tiempo y espacio. (Ej.: “Es de día”, “Son las horas de la mañana”).'), ('66', 'AVANZA: Reconoce los cambios a nivel espacial y temporal, relacionándolos con sus acciones cotidianas. (Ej.: “Hay que desayunar porque es de día”, “En la noche se duerme y está la luna”.'), ('100', 'LOGRA: Comienza a identificar nociones de tiempo y espacio como el día y la noche, hoy y mañana, haciéndolo visible en dibujos y diálogos.')],
                                       'Noción espacio-temporal', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION CONUNICATIVA
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Amplía sus oraciones al incluir mayor cantidad de palabras.'), ('66', 'AVANZA: Expresa situaciones de su interés, involucrando personas, lugares y momentos específicos de manera más coherente.'), ('100', 'LOGRA: Dice oraciones cortas que contienen sujeto, verbo y predicado, sin importar su estructura gramatical (por ejemplo: “mira Lorenzo yo voy a hacer los pocillos en su lugar”.')],
                                       'Oralidad', help='Seleccione valor', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Indaga constantemente las situaciones de su entorno, mencionando preguntas como: (“¿Por qué?”, “¿Cómo?”).'), ('66', 'AVANZA: Incluye más palabras en sus preguntas: (Ej.: “¿Qué desayunaste hoy?”, “¿Quién te trajo?”) Sus respuestas son acordes a las preguntas que le formulan.'), ('100', 'LOGRA: Realiza preguntas o afirmaciones que le permiten enriquecer su vocabulario.')],
                                       'Oralidad–Comunicación verbal', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Manifiesta palabras relacionadas con momentos significativos de sus contextos más cercanos. (Ej.: Mamá trajo coche”).'), ('66', 'AVANZA: Expresa y relaciona situaciones específicas del presente con momentos significativos pasados, construyendo sus frases más estructuradamente.'), ('100', 'LOGRA: Habla con sus compañeros y maestros de cosas significativas para él, como la familia, los juguetes, lugares, mascotas, situaciones cotidianas, entre otros.')],
                                       'Oralidad–Expresión verbal', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Al expresarse, menciona palabras relacionadas con nociones de tiempo y espacio al expresar sus oraciones. (Ej.: “No vino mañana”).'), ('66', 'AVANZA: Reconoce paulatinamente los cambios en ciertas palabras para referirse a un tiempo pasado o presente: (Ej.: “Yo trají mi león de colores”, “Comí huevo”, “Estoy pintando”, “Yo pinto”).'), ('100', 'LOGRA: En sus oraciones y diálogos empieza a usar tiempos verbales y ubicaciones de espacio (por ejemplo: “…los niños juegan en aeioTU y los papás fueron a la oficina y las mamás al trabajo…”).')],
                                       'Oralidad-Lenguaje verbal-Gramática', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Manifiesta su deseo por expresar gráficamente objetos, elementos o personas significativas de su entorno.'), ('66', 'AVANZA: Revisita experiencias significativas de su cotidianidad para plasmarlas gráficamente, señalando en sus trazos la representación de objetos o personas.'), ('100', 'LOGRA: Inicia el garabateo controlado,le da un significado a sus trazos comunicando sus ideas, vivencias, pensamientos y/o emociones.')],
                                       'Acercamiento al Lenguaje gráfico–Lenguaje escrito', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora materiales como marcadores, colores o pinceles de distintos grosores como medio para la expresión de sus ideas y pensamientos.'), ('66', 'AVANZA: Realiza trazos de distintas formas y tamaños describiendo ciertas características que le permitan relacionarlas con un objeto o elemento determinado.'), ('100', 'LOGRA: Incrementa la búsqueda de formas y curvas en sus dibujos incrementando su exploración en los procesos gráficos.')],
                                        'Lenguaje gráfico (1)', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Le otorga un sentido a las distintas creaciones gráficas que realiza, especialmente a sus garabateos.'), ('66', 'AVANZA: Relaciona sus creaciones gráficas con momentos, objetos y personas significativas de su mundo más cercano.'), ('100', 'LOGRA: Explica y da nombre a sus dibujos.')],
                                        'Lenguaje gráfico (2)', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa',group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica y reconoce a los compañeros con quienes tiene gustos e intereses en común.'), ('66', 'AVANZA: Inicia la construcción de acuerdos por medio de la expresión de ideas, pensamientos y emociones.'), ('100', 'LOGRA: Realiza juegos colectivos manifestando en ellos relaciones afectivas hacia sus compañeros.')],
                                        'Convivencia', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Expresa por medio de distintos lenguajes las situaciones significativas de su contexto más cercano.'), ('66', 'AVANZA: Propone a sus compañeros representar situaciones específicas que le permitan revisitar momentos significativos.'), ('100', 'LOGRA: Realiza juegos de roles, representando a las personas cercanas, situaciones que ha vivido o creado.')],
                                        'Identidad', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Muestra interés por ser partícipe de los momentos cotidianos.'), ('66', 'AVANZA: Realiza de manera constante acciones por si solo en las que antes requería el apoyo constante del adulto. (Por ejemplo usar una peinilla para arreglar su pelo) Se muestra más autónomo en los momentos cotidianos (por ejemplo, alimentación, cepillado de dientes, cambio de pañal o ir al baño, manifesta agrado por el desarrollo y participación en ellos.'), ('100', 'LOGRA: Se muestra más autónomo en los momentos cotidianos como: cepillado de dientes, cambio de pañal o ida al baño, alimentación manifestando agrado por el desarrollo y participación en ellos.')],
                                        'Autonomía',default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Muestra interés por ser partícipe de los momentos cotidianos.'), ('66', 'AVANZA: Otorga un significado a los acuerdos de convivencia y hace uso de los mismos en situaciones específicas.'), ('100', 'LOGRA: Se apropia de algunos acuerdos de convivencia como dar las gracias, pedir el favor, entre otros.')],
                                        'Convivencia–Toma de decisiones', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Percibe los espacios, personas y objetos que más le agradan.'), ('66', 'AVANZA: Explora las distintas relaciones que puede tener en su entorno, identificando las de su mayor interés y agrado para así construir vínculos más cercanos.'), ('100', 'LOGRA: Tiene sentimientos entrañables por compañeros, maestros, objetos y espacios.')],
                                        'Convivencia', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Evita de manera constante apoyarse en otros objetos para mantenerse en pie o movilizarse de un lugar a otro.'), ('66', 'AVANZA: Logra tener mayor estabilidad para mantener una postura corporal adecuada en diferentes espacios, ya sea en una posición estática o en movimiento.'), ('100', 'LOGRA: Tiene mayor equilibrio para mantenerse en pie sin desplazarse y moverse durante los desplazamientos (por ejemplo para subir y bajar escaleras con facilidad, alternando los pies).')],
                                        'Orientación temporal y espacial (1)', help='Seleccione valor', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Experimenta los elementos de su entorno y se cuestiona sobre el uso de los mismos por medio de la exploración.'), ('66', 'AVANZA: Enriquece sus juegos al relacionar la funcionalidad de un objeto con las posibilidades de movimiento que le brinda su cuerpo.'), ('100', 'LOGRA: Incluye objetos dentro de sus juegos (por ejemplo: balones, lazos, cajas, entre otros), utilizándolos con mayor habilidad.')],
                                        'Orientación temporal y espacial (2)', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Observa y explora los lugares en los que se encuentra para descubrir las diversas posibilidades de desplazamiento con su cuerpo.'), ('66', 'AVANZA: Reconoce las diferencias de las nociones de espacio al señalar determinados elementos que hacen parte de su entorno. Muestra interés por ser partícipe de melodías o canciones que realicen indicaciones sobre estas nociones.'), ('100', 'LOGRA: Sigue las indicaciones que se relacionan con nociones de espacio como: arriba y abajo, un lado y otro, atrás y adelante.')],
                                        'Orientación temporal y espacial (3)', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce que al flexionar sus rodillas tiene la posibilidad de impulsarse desde el lugar en que se encuentre.'), ('66', 'AVANZA: Tiene un mayor impulso al flexionar sus piernas sin la necesidad de apoyarse de algún elemento del espacio.'), ('100', 'LOGRA: Es capaz de saltar con los dos pies juntos a una distancia corta del suelo.')],
                                        'Orientación temporal y espacial (4)', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica las partes de su cuerpo que usa con mayor frecuencia percibiendo las distintas posibilidades que le ofrece cada una de estas. (Brazos, piernas, manos, pies).'), ('66', 'AVANZA: Percibe y hace uso de las partes de su cuerpo al indicarle que mueva alguna de estas. Inicia sus primeras comparaciones al tocarse por sí mismo y a los otros.'), ('100', 'LOGRA: Nombra y Señala las partes del cuerpo en sí mismo, en las demás personas, en los muñecos y animales.')],
                                        'Imagen corporal (1)', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre las diferentes posibilidades de movimiento que le brinda su cuerpo.'), ('66', 'AVANZA: Hace uso de las distintas posturas de su cuerpo para compararlo con las posiciones corporales de animales y personas que convocan su interés.'), ('100', 'LOGRA: Representa a través de su cuerpo diferentes acciones de personas y animales.')],
                                        'Imagen corporal (2)', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Percibe las diversas funcionalidades que le puede brindar un objeto por medio del contacto con los mismos.'), ('66', 'AVANZA: Identifica los distintos usos de un objeto al explorarlos y moverlos con las partes de su cuerpo.'), ('100', 'LOGRA: Realiza ejercicios más precisos en los que requiere utilizar ciertas partes de su cuerpo de forma independiente. (Por ejemplo: movimiento de la mano para dibujar, del brazo para lanzar, del pie para patear, agarre de los objetos, entre otros).')],
                                        'Concepto de cuerpo', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora las distintas superficies en las que puede intentar realizar saltos cortos.'), ('66', 'AVANZA: Realiza flexión de sus rodillas para lograr un mayor impulso al momento del salto.'), ('100', 'LOGRA: Saltar en dos pies.')],
                                        'Control Postural-Tonicidad (1)', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Tiene un mayor equilibrio de su cuerpo al no apoyarse en objetos que puede encontrar en su entorno.'), ('66', 'AVANZA: Mantiene una postura corporal más estable acorde a las superficies en las que se encuentre al levantarse y agacharse.'), ('100', 'LOGRA: Agacharse y levantarse.')],
                                        'Control Postural-Tonicidad (2)', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string=' Corporal', group_operator=False, store=True)

    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Percibe y disfruta los distintos cambios y sensaciones que le ofrece su cuerpo en un espacio determinado.'), ('66', 'AVANZA: Combina diferentes movimientos, posturas y cambios de velocidades de su cuerpo.'), ('100', 'LOGRA: Experimenta sensaciones más arriesgadas (por ejemplo: montar en columpio, correr más velozmente de lo normal, rodar, lanzarse contra el suelo para deslizarse, entre otros).')],
                                        'Locomotoras (1)', help='Seleccione valor', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Tiene una mayor estabilidad en su marcha al no apoyarse de objetos.'), ('66', 'AVANZA: Explora las distintas posibilidades de la marcha, al descubrir que puede hacer pasos de distancia corta, media o larga.'), ('100', 'LOGRA: Caminar.')],
                                        'Locomotoras (2)', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre que al caminar de forma más rápida puede adquirir una mayor velocidad para correr.'), ('66', 'AVANZA: Explora las distintas velocidades que le ofrece su cuerpo al correr cayendo y levantándose de manera constante.'), ('100', 'LOGRA: Correr.')],
                                        'Locomotoras (3)', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora diferentes espacios en los cuales realiza distintas posturas para subirse, y así saltar desde una distancia corta del suelo.'), ('66', 'AVANZA: Disminuye su temor y se arriesga a realizar saltos en superficies con distintas alturas, buscando alternativas con su cuerpo para amortiguar su caída.'), ('100', 'LOGRA: Saltar sobre diferentes alturas.')],
                                        'Locomotoras (4)', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre de manera espontánea las diversas posturas y movimientos que le ofrece su cuerpo.'), ('66', 'AVANZA: Tiene una intencionalidad en cada movimiento de su cuerpo para atravesar obstáculos o disfrutar de sus juegos.'), ('100', 'LOGRA: Practica y/o combina voluntariamente movimientos como: reptar, gatear, caminar, correr, saltar, rodar, trepar y lanzar.')],
                                        'Locomotoras (5)', default='0')
    indicador_proc31 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Camina hacia adelante intentando girar la cabeza hacia atrás para observar el espacio.'), ('66', 'AVANZA: Es capaz de caminar hacia atrás, desplazándose de manera pausada, intentando girar constantemente su cabeza para evitar obstáculos.'), ('100', 'LOGRA: Descubre que puede caminar hacia atrás.')],
                                        'Locomotoras (6)', default='0')
    indicador_proc32 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora movimientos y posturas de su cuerpo para intentar superar obstáculos.'), ('66', 'AVANZA: Realiza una determinada postura, acorde al obstáculo que encuentre para lograr atravesarlo.'), ('100', 'LOGRA: Comienza a realizar ejercicios que requieren mayor precisión y equilibrio, como atravesar obstáculos y seguir caminos.')],
                                        'Locomotoras (7)', default='0')
    indicador_proc33 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre los movimientos progresivos que puede realizar con su cuerpo.'), ('66', 'AVANZA: Explora los cambios de velocidad con su cuerpo al desplazarse en distintos espacios y superficies.'), ('100', 'LOGRA: Realiza cambios de velocidad en su desplazamiento.')],
                                        'Locomotoras (8)', default='0')
    indicador_proc34 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Por medio del movimiento con sus pies reconoce que puede explorar las posibilidades que le brinda un objeto.'), ('66', 'AVANZA: Se interesa por manipular de forma constante con sus pies, objetos de distintos tamaños, adquiriendo mayor habilidad en este proceso.'), ('100', 'LOGRA: Inicia la coordinación ojo-pie, evidente cuando golpea balones u otros objetos con los pies de forma coordinada.')],
                                        'Locomotoras (9)', default='0')
    indicador_proc35 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora distintos objetos de tamaño pequeño haciendo uso de todos sus dedos.'), ('66', 'AVANZA: Adquiere mayor habilidad y un mejor agarre al no dejar caer con frecuencia objetos pequeños, pasándolos de una mano a otra, al dejarlos caer intencionalmente y agarrarlos nuevamente.'), ('100', 'LOGRA: Logra con mayor facilidad tomar entre los dedos índice y pulgar objetos pequeños.')],
                                        'Manipulación (1)', default='0')
    indicador_proc36 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Hace uso tanto de las palmas y dedos de ambas manos para tomar objetos de diferentes tamaños, y así explorar sus distintas funcionalidades.'), ('66', 'AVANZA: Tiene un mejor agarre de los objetos con una sola mano, explorado distintos tipos de agarre, teniendo una intencionalidad de los movimientos que desea realizar para el uso de un objeto.'), ('100', 'LOGRA: Demuestra habilidad para realizar movimientos coordinados entre mano y ojo, lo que le permite desarrollar acciones como: encajar y desencajar, enhebrar, picar, rellenar, tapar y destapar, modelar y usar las tijeras para recortar diversos materiales.')],
                                        'Manipulación (2)', default='0')
    indicador_proc37 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca distintas alternativas con su cuerpo para desplazarse de un lugar a otro llevando uno o varios elementos en sus manos.'), ('66', 'AVANZA: Adquiere mayor equilibrio y estabilidad en su marcha, para llevar consigo objetos de un lugar a otro, intentando atravesar obstáculos.'), ('100', 'LOGRA: Logra llevar objetos de un lado a otro evitando dejarlos caer.')],
                                        'Manipulación (3)', default='0')

    # DIMENSION CREATIVA
    indicador_proc38 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica por medio de la exploración y el contacto con los otros las situaciones que más le agradan y llaman su atención.'), ('66', 'AVANZA: Encuentra en el juego de roles un medio para representar personas y espacios que son de su interés, explorando la diversidad de materiales que hay a su alrededor.'), ('100', 'LOGRA: A través de sus juegos representa situaciones de su realidad.')],
                                        'Expresión', help='Seleccione valor', default='0')
    indicador_proc39 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Es consciente que al comunicarse en sus distintos lenguajes puede expresar sus ideas y pensamientos.'), ('66', 'AVANZA: Se interesa por participar en las relaciones que se dan con los otros, evidenciando la necesidad de expresar sus sentires.'), ('100', 'LOGRA: Comienza a interactuar con sus pares y adultos mediante juegos individuales y colectivos en los que expresa sus ideas y pensamientos.')],
                                        'Expresión-Creatividad', default='0')
    indicador_proc40 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Buscar ser partícipe de las relaciones que se dan en su entorno mostrando un interés constante.'), ('66', 'AVANZA: Comunica sus ideas y pensamientos como estrategia para dar solución a algún problema.'), ('100', 'LOGRA: Resuelve pequeños problemas y conflictos, fortaleciendo su relación con el entorno.')],
                                        'Resolución de conflictos-Percepción', default='0')
    indicador_proc41 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora su cuerpo como medio para crear sonidos, participando activamente en experiencias en donde se involucre la música.'), ('66', 'AVANZA: Percibe por medio de sus sentidos la creación y la escucha de diversas melodías, experimentando con los elementos de su entorno. Realiza movimientos acordes al ritmo de alguna canción.'), ('100', 'LOGRA: Se interesa por experimentar el mundo del sonido, los ritmos, composiciones musicales y de movimiento a través de la escucha y el movimiento.')],
                                        'Sentido estético', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 42):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0':
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_exploradores'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegExploradores, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 42):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 42):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegExploradores, self).write(vals)

        return seg


class SegAventureros(models.Model):
    _name = "conectu_ninos.seg_aventureros"
    _description = "Registro Seguimiento periodico Nivel Aventureros"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_aventureros')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_aventureros'],
            'docs': self.env['conectu_ninos.seg_aventureros'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                 'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                 'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                 'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                 'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                 'indicador_proc26', 'indicador_proc27', 'indicador_proc28', 'indicador_proc29', 'indicador_proc30',
                 'indicador_proc31', 'indicador_proc32', 'indicador_proc33', 'indicador_proc34', 'indicador_proc35',
                 'indicador_proc36', 'indicador_proc37', 'indicador_proc38', 'indicador_proc39', 'indicador_proc40',
                 'indicador_proc41')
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
            rec.prom_corporal = (int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(rec.indicador_proc23)
                                 + int(rec.indicador_proc24) + int(rec.indicador_proc25)
                                 + int(rec.indicador_proc26) + int(rec.indicador_proc27)
                                 + int(rec.indicador_proc28) + int(rec.indicador_proc29)
                                 + int(rec.indicador_proc30) + int(rec.indicador_proc31)
                                 + int(rec.indicador_proc32) + int(rec.indicador_proc33)
                                 + int(rec.indicador_proc34) + int(rec.indicador_proc35)
                                 + int(rec.indicador_proc36) + int(rec.indicador_proc37)) / 17
            rec.prom_creativa = (int(rec.indicador_proc38) + int(rec.indicador_proc39) + int(
                rec.indicador_proc40) + int(rec.indicador_proc41)) / 4
            rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa + rec.prom_socioafectiva + rec.prom_corporal
                                + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo', required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Compara los objetos de su entorno desde características que los identifican.'), ('66', 'AVANZA: Hace correspondencia entre los objetos por algún característica que los identifica.'), ('100', 'LOGRA: Asocia objetos, los clasifica y ordena de acuerdo con diferentes criterios como: color, forma, tamaño, textura.')],
                                       'Clasificación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Comprende que hay secuencias de acciones (Por ejemplo las acciones que suceden en un día).'), ('66', 'AVANZA: Relaciona las acciones que sucede en un día con nociones de tiempo.'), ('100', 'LOGRA: Al expresar oraciones utiliza nociones de tiempo (el día, la noche, hoy y mañana), aunque continúa mezclando los tiempos gramaticales (por ejemplo: “ ayer pinté el manejador del carro y mañana le eche escarchita”).')],
                                       'Noción temporal', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica eventos pasados y presentes.'), ('66', 'AVANZA: Establece la diferencia de los eventos pasados y presentes.'), ('100', 'LOGRA: Relaciona eventos y experiencias pasadas, con situaciones de la actualidad (por ejemplo: “Las arañas no son insectos, son arácnidos, cierto eso me lo enseño mi mamá”).')],
                                       'Predicción, Inferencia, planeación, construcción de hipótesis', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Tiene una creación más consciente de algunas formas en sus dibujos.'), ('66', 'AVANZA: En sus dibujos comienza representa características particulares de lo que le rodea.'), ('100', 'LOGRA: Sus dibujos son un poco más complejos lo cual le posibilita relacionarlas con personas, lugares y experiencias vividas.')],
                                       'Representación gráfica', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce características propias de situaciones y objetos.'), ('66', 'AVANZA: Relaciona conocimientos previos y nuevos para explicar lo que caracteriza un objeto o situación.'), ('100', 'LOGRA: Realiza descripciones de sus construcciones o de visualización de cuentos, láminas o libros (sobre los personajes, situaciones, entornos).')],
                                       'Asociación', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce nociones de cantidad como hay muchos o hay pocos.'), ('66', 'AVANZA: Hace conteo sin relacionar el número con el objeto.'), ('100', 'LOGRA: Realiza conteos de elementos y objetos comenzando asociar el número con la cantidad, aunque la enumeración continua siendo desordenada, ejemplo: 1, 2, 3, 4, 8, 15, 7.')],
                                       'Noción numérica', default='0')
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora la forma de los objetos.'), ('66', 'AVANZA: Experimenta la funcionalidad de los objetos.'), ('100', 'LOGRA: Compara un objeto con otro, encontrando similitudes y diferencias según su forma y su funcionalidad cuadrada, circular, triangular o rectangular. (Por ejemplo: sabe que algunas ruedan; otras las organiza por sus lados y otras los apoya sobre sus puntas).')],
                                       'Numero geométrica', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Desde las acciones con los objetos descubre el volumen de los objetos.'), ('66', 'AVANZA: En sus construcciones empiezan a aparecer formas tridimensionales.'), ('100', 'LOGRA: Empieza a representar lugares, personas, objetos con formas tridimensional y explica su ubicación, la de un objeto o la de una persona, nombrando la distancia (está cerca, lejos) y la posición que existe entre estos y él.')],
                                       'Noción espacio Temporal', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora el tamaño de los objetos que le rodean.'), ('66', 'AVANZA: Compara el tamaño del objeto que le rodean.'), ('100', 'LOGRA: Organiza los objetos que le rodean de acuerdo al tamaño (pequeño, mediano, grande) clasificándolos desde sus criterios personales.')],
                                       'Noción medida', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva',group_operator=False, store=True)

    # DIMENSION CONUNICATIVA
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica situaciones que le suceden a él y a sus compañeros en su cotidianidad.'), ('66', 'AVANZA: Le da una secuencia temporal a las experiencias cotidianas.'), ('100', 'LOGRA: Comparte descripciones y narraciones de sus experiencias cotidianas.')],
                                        'Oralidad', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Conecta ideas y situaciones entre sí.'), ('66', 'AVANZA: Ubica las situaciones que le interesan dentro de un contexto.'), ('100', 'LOGRA: Interpreta, predice, argumenta, y/o realiza hipótesis ante la comprensión de lecturas y situaciones reales o imaginarias.')],
                                        'Lectura (1)', default='0')
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Le da significados a sus producciones gráficas y escritas.'), ('66', 'AVANZA: Diferencia sus producciones gráficas y escritas, incluyendo diferentes símbolos.'), ('100', 'LOGRA: Acompaña sus producciones (dibujos, escritos y construcciones), con explicaciones verbales y símbolos que representa palabras.')],
                                        'Escritura', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce eventos pasados y presentes.'), ('66', 'AVANZA: Representa eventos pasados y presentes.'), ('100', 'LOGRA: A través de sus dibujos y escritos menciona eventos pasados y presentes.')],
                                        'Desarrollo  gráfico', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce o pregunta sobre las nuevas palabras que escucha.'), ('66', 'AVANZA: Le da un contexto a las nuevas palabras que escucha.'), ('100', 'LOGRA: Realiza lectura de imágenes incorporando nuevas palabras a su vocabulario.')],
                                        'Lectura (2)', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Le interesan las experiencias y juegos colectivos.'), ('66', 'AVANZA: Busca involucrarse en las experiencias y juegos colectivos.'), ('100', 'LOGRA: Participa y coopera en juegos y experiencias grupales.')],
                                        'Juego Cooperativo', default='0')
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce características que lo identifican.'), ('66', 'AVANZA: Identifica características en sus compañeros a las cuales le atribuye su identidad.'), ('100', 'LOGRA: Comprende ciertas diferencias de su identidad (responde si es niño o niña, nombra ciertas características).')],
                                        'Construcción de  identidad', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce la participación de sus compañeros y de otros en las diversas experiencias que vive.'), ('66', 'AVANZA: Busca entender las dinámicas y acuerdos establecidos colectivamente, desde la participación en las experiencias y juegos colectivos.'), ('100', 'LOGRA: Durante los momentos cotidianos y juegos puede esperar su turno, respondiendo a los acuerdos generados en un juego de roles o un juego participativo con reglas.')],
                                        'Autorregulación', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Expresa pensamientos e ideas que reafirmen su yo, a través del reconocimiento de momentos que le permiten participar independientemente.'), ('66', 'AVANZA: Busca asumir pequeñas responsabilidades en procesos relacionados con los momentos cotidianos.'), ('100', 'LOGRA: Es más independiente en los momentos cotidianos (alimentación, cepillado de dientes, cambio de ropa, experiencias del aula, entre otros).')],
                                        'Procesos de Autonomía', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Desarrolla sentimiento más entrañable hacia sus compañeros.'), ('66', 'AVANZA: Establece relaciones más cercanas con un grupo de compañeros en donde intercambian gustos e intereses.'), ('100', 'LOGRA: Se interesa por el cuidado de sus compañeros (ayuda mutua en los momentos cotidianos, preocupación por el llanto de un compañero, entre otros).')],
                                        'Construcción de  vínculos', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce algunos de sus sentimientos y emociones.'), ('66', 'AVANZA: Busca exteriorizar sus estados emocionales.'), ('100', 'LOGRA: Busca nuevas estrategias para expresar sus sentimientos (lenguaje gestual, verbal, dibujo, escritura no convencional, entre otros).')],
                                        'Comunicación', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza movimientos más exigentes en un espacio determinado.'), ('66', 'AVANZA: Involucra en sus movimientos el uso de objetos complejizando sus movimientos.'), ('100', 'LOGRA: Realiza juegos que implican coordinación para usar objetos en un espacio determinado.')],
                                        'Orientación espacial (1)', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Lanza balones probando su fuerza.'), ('66', 'AVANZA: Busca tener precisión en sus lanzamientos de balones.'), ('100', 'LOGRA: Lanza y golpea un balón flexionando una pierna hacia atrás y luego hacia adelante.')],
                                        'Orientación espacial (2)', default='0')
    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre las relaciones de contrastes y de opuestos.'), ('66', 'AVANZA: Reconoce los procesos de contraste y de opuesto.'), ('100', 'LOGRA: Sigue indicaciones que se relacionen con opuestos como: alto-bajo, arriba-abajo, encima-debajo, adelante-atrás, entre otros.')],
                                        'Orientación espacial (3)', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Baja y sube las escaleras sin alternar los pies.'), ('66', 'AVANZA: Intenta subir y bajar las escaleras alternando los pies.'), ('100', 'LOGRA: Alterna los pies para subir y bajar escaleras (colocando un pie cada escalón).')],
                                        'Orientación espacial (4)', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica características corporales propias.'), ('66', 'AVANZA: Identifica características propias en contraste con las características de sus compañeros.'), ('100', 'LOGRA: Identifica y relaciona sus características corporales con las de sus compañeros o adultos (el color de ojos, el largo del cabellos, entre otros).')],
                                        'Imagen corporal (1)', default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica características del contexto que le rodea.'), ('66', 'AVANZA: Interioriza las características del contexto.'), ('100', 'LOGRA: Realiza imitaciones de personas, animales y de situaciones que ha observado.')],
                                        'Imagen corporal (2)', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: A través de la exploración y la observación se percata de su esquema corporal.'), ('66', 'AVANZA: De manera más detallada reconoce partes de su cuerpo.'), ('100', 'LOGRA: Reconoce la totalidad de su cuerpo y cada una de sus partes: Nombrándolas Comparándolas, relacionándolas en sí mismo, en otros o con imágenes de libros y/o revistas.')],
                                        'Concepto de cuerpo (1)', default='0')
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Encuentra que sus acciones corporales tienen consecuencias sobre su cuerpo.'), ('66', 'AVANZA: Descubre sensaciones que le produce su cuerpo a través de sus movimientos y exploraciones.'), ('100', 'LOGRA: Identifica y nombra las sensaciones que le produce su cuerpo a través de sus movimientos y exploraciones (por ejemplo cuando su corazón se acelera al correr, las sensaciones al tocar diferentes texturas, entre otros).')],
                                        'Concepto de cuerpo (2)', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Encuentra posibilidades de movimiento de su cuerpo en los momentos cotidianos.'), ('66', 'AVANZA: Busca independencia a partir del dominio de su cuerpo en acciones dentro de los momentos cotidianos.'), ('100', 'LOGRA: Demuestra mayores destrezas en la participación de los momentos cotidianos (como cepillarse los dientes, colocarse los zapatos, utilizar los cubiertos, vestirse y desvestirse, entre otros).')],
                                        'Conciencia corporal (1)', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora lo que puede hacer con su cuerpo en un espacio determinado.'), ('66', 'AVANZA: Prueba el equilibrio de su cuerpo desde la exploración de diversas posturas en un espacio determinado.'), ('100', 'LOGRA: En sus juegos busca otro tipo de posturas corporales, manteniendo el equilibrio de su propio cuerpo, para: Lograr sostenerse sobre un pie durante algunos segundos. Estando en pie, puede agacharse y colocar una rodilla sobre el suelo, sin perder el equilibrio.')],
                                        'Control Postural', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

    indicador_proc31 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Experimenta otros movimientos en varias superficies.'), ('66', 'AVANZA: Se interesa por mantener un movimiento durante un tiempo considerable.'), ('100', 'LOGRA: Mantiene el equilibrio en la ejecución de diferentes movimientos como caminar, correr, saltar y trepar, sobre varias superficies y planos (bajo, medio, alto).')],
                                        'Locomotoras (1)', default='0')
    indicador_proc32 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Es más consiente de las posibilidades de su cuerpo en relación a la velocidad.'), ('66', 'AVANZA: Controla su cuerpo para adquirir diversas velocidades.'), ('100', 'LOGRA: Aumenta, disminuye y controla su velocidad atravesando obstáculos con facilidad y demostrando mayor control sobre sus movimientos.')],
                                        'Locomotoras (2)', default='0')
    indicador_proc33 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Tiene mayor habilidad para realizar movimientos con su cuerpo.'), ('66', 'AVANZA: Busca movimientos que le impliquen mayor exigencia y esfuerzo.'), ('100', 'LOGRA: Crea y recrea nuevas formas de movimiento valiéndose de diferentes elementos como pelotas, llantas y aros, entre otros.')],
                                        'Locomotoras (3)', default='0')
    indicador_proc34 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca experiencias de movimiento más precisos preferiblemente con uno de los lados de su cuerpo (Izquierda- derecha).'), ('66', 'AVANZA: Domina con mayor seguridad uno de los lados de su cuerpo.'), ('100', 'LOGRA: En sus dinámicas cotidianas evidencia preferencia por la mitad del cuerpo alternando su uso (izquierda-derecha).')],
                                        'Locomotoras (4)', default='0')
    indicador_proc35 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora diferentes herramientas para realizar algunos trazos.'), ('66', 'AVANZA: Busca experiencias en las que pueda fortalecer sus movimientos.'), ('100', 'LOGRA: Realiza movimientos precisos para escribir, pintar, modelar, entorchar, plegar, abrir y cerrar las tijeras, entre otros.')],
                                        'De manipulación (1)', default='0')
    indicador_proc36 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Manipula diferentes tamaños de papel para realizar sus grafías.'), ('66', 'AVANZA: Ubica de mejor manera sus trazos aprovechando el espacio del papel.'), ('100', 'LOGRA: Dibuja, pinta y traza líneas tratando de no sobrepasar los límites de los formatos (tamaños de papel en pliego, medio pliego, carta, media carta, entre otros.)')],
                                        'De manipulación (2)', default='0')
    indicador_proc37 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por jugar y manejar objetos pequeños.'), ('66', 'AVANZA: Se evidencia mayor precisión en el agarre de objetos pequeños.'), ('100', 'LOGRA: Manipula con mayor precisión objetos pequeños como: botones, canicas y palillos que le permiten realizar nuevas construcciones, sujetándolos con los dedos índice y pulgar.')],
                                        'De manipulación (3)', default='0')

    # DIMENSION CREATIVA
    indicador_proc38 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Disfruta la exploración de diferentes materiales y formas de expresión.'), ('66', 'AVANZA: Busca representar significados a través de los materiales y los diversos tipos de expresión.'), ('100', 'LOGRA: Comunica sus sentimientos y pensamientos a través de diferentes expresiones como: la pintura, el dibujo, la escultura, el modelado, entre otros; aumentando su capacidad de invención y formulación de cuestionamientos sobre su entorno.')],
                                        'Expresión', default='0')
    indicador_proc39 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Percibe su cotidianidad desde ideas, recuerdos, experiencias, objetos de los cuales habla.'), ('66', 'AVANZA: Representa por medio del juego objetos, personas o situaciones de su cotidianidad.'), ('100', 'LOGRA: En sus juegos recrea situaciones vividas, reinventándolas y tratando de dar un nuevo significado a su realidad.')],
                                        'Percepción', default='0')
    indicador_proc40 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora diferentes tipos de materiales y medios.'), ('66', 'AVANZA: Busca las posibilidades de uso de los materiales y medios que explora.'), ('100', 'LOGRA: Da diferentes usos no convencionales a materiales naturales, reciclados y didácticos en sus juegos y construcciones.')],
                                        'Recursividad', default='0')
    indicador_proc41 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Plantea formas diferentes de relacionarse con su entorno a partir de las exploraciones que hace.'), ('66', 'AVANZA: Hace procesos de razonamiento frente a las situaciones que se le presentan dentro de sus exploraciones.'), ('100', 'LOGRA: Al enfrentar un problema o conflicto, encuentra diferentes maneras de solucionarlo.')],
                                        'Resolución de problemas', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 42):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0':
                    raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_aventureros'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegAventureros, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 42):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 42):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError("La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegAventureros, self).write(vals)

        return seg


class SegInvestigadores(models.Model):
    _name = "conectu_ninos.seg_investigadores"
    _description = "Registro Seguimiento periodico Nivel Investigadores"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_investigadores')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_investigadores'],
            'docs': self.env['conectu_ninos.seg_investigadores'].browse(docids)
        }

    @api.depends('indicador_proc1', 'indicador_proc2', 'indicador_proc3', 'indicador_proc4', 'indicador_proc5',
                 'indicador_proc6', 'indicador_proc7', 'indicador_proc8', 'indicador_proc9', 'indicador_proc10',
                 'indicador_proc11', 'indicador_proc12', 'indicador_proc13', 'indicador_proc14', 'indicador_proc15',
                 'indicador_proc16', 'indicador_proc17', 'indicador_proc18', 'indicador_proc19', 'indicador_proc20',
                 'indicador_proc21', 'indicador_proc22', 'indicador_proc23', 'indicador_proc24', 'indicador_proc25',
                 'indicador_proc26', 'indicador_proc27', 'indicador_proc28', 'indicador_proc29', 'indicador_proc30',)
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
                rec.indicador_proc20) + int(rec.indicador_proc21) + int(rec.indicador_proc22) + int(rec.indicador_proc23) + int(rec.indicador_proc24) + int(
                rec.indicador_proc25) + int(rec.indicador_proc26) + int(rec.indicador_proc27)) / 12
            rec.prom_creativa = (int(rec.indicador_proc28) + int(rec.indicador_proc29) + int(rec.indicador_proc30)) / 3
            rec.prom_general = (rec.prom_cognitiva + rec.prom_comunicativa +
                                    rec.prom_socioafectiva + rec.prom_corporal + rec.prom_creativa) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', help='Periodo', required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # DIMENSION COGNITIVA
    indicador_proc1 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica las características de los objetos.'), ('66', 'AVANZA: Ordena los objetos por sus características.'), ('100', 'LOGRA: Realiza seriación de objetos, compara y ordena objetos de acuerdo con sus diferencias (por ejemplo del más pequeño al más grande, por secuencias de color o de forma, etc).')],
                                       'Seriación', help='Seleccione valor', default='0')
    indicador_proc2 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica diferentes formas en los objetos y elementos de su entorno. Ordena los objetos de acuerdo con su forma.'), ('66', 'AVANZA: Compara formas de los objetos e Identifica formas geométricas.'), ('100', 'LOGRA: Encuentra formas geométricas en los objetos (cuadrado, círculo, triángulo, rectángulo) relacionando estas características con elementos de su entorno. (La forma de la puerta, de la ventana, de objetos redondos como el balón, entre otros).')],
                                       'Noción Geométrica', default='0')
    indicador_proc3 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica muchos y pocos, cuando agrupa objetos.'), ('66', 'AVANZA: Realiza conteo de elementos.'), ('100', 'LOGRA: Compara pequeños grupos de objetos, encontrando relaciones de cantidad como: hay más que, hay menos que, es igual que, relacionando este conteo con un número.')],
                                       'Noción Numérica', default='0')
    indicador_proc4 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora formas no convencionales para medir tamaños y distancias.'), ('66', 'AVANZA: Realiza comparaciones entre objetos por su tamaño (grande, mediano pequeño) y de distancia (cerca–lejos).'), ('100', 'LOGRA: Compara el tamaño de los objetos y espacios, valiéndose de formas no convencionales (como pies, manos y diferentes elementos que encuentra en su entorno sogas, palos, fichas, entre otros) y convencionales (regla, metro) de medición.')],
                                       'Noción medida', default='0')
    indicador_proc5 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Identifica las diferentes situaciones que ocurren en los días de la semana.'), ('66', 'AVANZA: Relaciona estas situaciones cotidianas con el tiempo y el espacio en donde las vive.'), ('100', 'LOGRA: Comienza a reconocer los días de la semana, aunque todavía sigue mezclándolos entre el día de la semana y el tiempo (ayer, hoy y mañana).')],
                                       'Noción espacio-temporal', default='0')
    indicador_proc6 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca estrategias que le ayuden en la resolución de problemas de su cotidianidad.'), ('66', 'AVANZA: Recuerda estrategias utilizadas para la resolución de problemas.'), ('100', 'LOGRA: Realiza hipótesis y teorías retomando situaciones vividas e imaginarias para resolver situaciones que se le presenten en su cotidianidad.')],
                                       'Planeación, Predicción, Inferencia', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva',
                                    help='Cognitiva', group_operator=False, store=True)

    # DIMENSION CONUNICATIVA
    indicador_proc7 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Descubre su gusto por la lectura y por la posibilidad de hacer interpretación de las imágenes y personajes.'), ('66', 'AVANZA: Relaciona las situaciones narradas con las imágenes haciendo predicciones de lo que puede ocurrir.'), ('100', 'LOGRA: Disfruta la lectura de textos e imágenes, interpretando y haciendo predicciones, generando argumentaciones y creando personajes, entre otros.')],
                                       'Oralidad y procesos de lectura', help='Seleccione valor', default='0')
    indicador_proc8 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Sigue conversaciones desde intervenciones en ocasiones descontextualizadas.'), ('66', 'AVANZA: Participa de diálogos con intervenciones  más  contextualizadas.'), ('100', 'LOGRA: Hace conversaciones con otros, dando explicaciones más elaboradas a los cuestionamientos y preguntas que se le hacen, incorporando nuevas palabras a su vocabulario.')],
                                       'Oralidad (1)', default='0')
    indicador_proc9 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Utiliza palabras relacionadas con la noción de tiempo sin un orden establecido.'), ('66', 'AVANZA: Relaciona algunas de estas palabras con las situaciones narradas.'), ('100', 'LOGRA: Utiliza los adverbios de tiempo de manera consciente, aunque continúa mezclándolos, por ejemplo: “mañana fuimos”, “ayer iré al parque”, entre otros.')],
                                       'Oralidad (2)', default='0')
    indicador_proc10 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca comunicarse desde su escritura no convencional incluyendo dibujos que se acercan a las formas de las letras convencionales y garabatos sin un orden establecido.'), ('66', 'AVANZA: Identifica en su contexto números, letras y comienza incluirlos en su escritura más consciente.'), ('100', 'LOGRA: Se comunica a través de formas no convencionales de escritura (garabatos, pseudoletras) y convencionales (letras y números), en donde realiza comparaciones de letras, números y frases que se encuentran en su ambiente, complejizando de esta manera sus escritos.')],
                                        'Escritura (1)', default='0')
    indicador_proc11 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Comienza a identificar la escritura y el dibujo como procesos diferentes.'), ('66', 'AVANZA: Empieza a escribir su nombre aunque no utiliza las letras convencionales.'), ('100', 'LOGRA: Escribe su nombre e identifica sus letras dentro de otras palabras.')],
                                        'Escritura (2)', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa',
                                       help='Comunicativa', group_operator=False, store=True)

    # DIMENSION SOCIO-AFECTIVA
    indicador_proc12 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Expresa sus emociones de diferentes formas.'), ('66', 'AVANZA: Reconoce sus emociones y las identifica.'), ('100', 'LOGRA: Comienza a tener más control frente a sus emociones y estados de ánimo, expresándolos mediante el diálogo, el gesto, la escritura o el dibujo.')],
                                        'Autorregulación', help='Seleccione valor', default='0')
    indicador_proc13 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Responde a los acuerdos establecidos a nivel grupal.'), ('66', 'AVANZA: Promueve el cumplimiento de acuerdos en diversas situaciones.'), ('100', 'LOGRA: Participa en la resolución de conflictos, construcción de acuerdos y responsabilidades y los tiene en cuenta en los diferentes espacios en los cuales se encuentre (el parque, el aula, el comedor, entre otros).')],
                                        'Resolución de conflictos', default='0')
    indicador_proc14 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Busca diversas estrategias para expresarse.'), ('66', 'AVANZA: Toma decisiones en la relación con otros.'), ('100', 'LOGRA: Se expresa libremente tomando decisiones, asumiendo diferentes roles al interior de juego, mostrando sus gustos, opiniones, ideas e inconformidades frente a las situaciones que a diario se le presentan, teniendo en cuenta las de sus compañeros y adultos.')],
                                        'Toma de decisiones', default='0')
    indicador_proc15 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por participar de las acciones de los momentos cotidianos.'), ('66', 'AVANZA: Se interesa por asumir responsabilidades dentro de las acciones de los momentos cotidianos.'), ('100', 'LOGRA: Es más autónomo en el desarrollo de acciones de los momentos cotidianos (como ir al baño, peinarse solo, lavarse las manos, usar los cubiertos, vestirse, entre otros).')],
                                        'Autonomía', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva',
                                        help='Socio-Afectiva', group_operator=False, store=True)

    # DIMENSION CORPORAL
    indicador_proc16 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Tiene equilibrio y coordinación al desplazarse sobre diferentes superficies y planos.'), ('66', 'AVANZA: Relaciona sus movimientos con posiciones como afuera, dentro, izquierda, derecha, adelante, atrás.'), ('100', 'LOGRA: Tiene mayor seguridad y propiedad en sus movimientos, lo que le permite caminar sobre diferentes superficies y planos (alto, medio, bajo), y articular diferentes posiciones y desplazamientos.')],
                                        'Orientación espacial (1)', default='0')
    indicador_proc17 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Hace representaciones sin importar el tamaño del papel (grande, pequeño, mediano).'), ('66', 'AVANZA: Dibuja, pinta y traza líneas tratando de no sobrepasar los límites de los formatos.'), ('100', 'LOGRA: Se evidencia en sus juegos y producciones el interés por utilizar espacios definidos para desarrollar sus producciones. Por ejemplo delimitar sus trazos según el tamaño del papel (grande, pequeño, mediano) que desea usar o definir el rincón o lugar del centro a explorar de acuerdo al interés que tenga (para construir, representar, simbolizar).')],
                                        'Orientación espacial (2)', default='0')
    indicador_proc18 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Reconoce las características de su cuerpo.'), ('66', 'AVANZA: Relaciona las características de su cuerpo con movimientos, sonidos de otras personas, animales y de situaciones que ha observado.'), ('100', 'LOGRA: Representa a través de su cuerpo personas, animales, situaciones que ha observado y otras que no pertenecen a su contexto (los animales del bosque, los astronautas, entre otros).')],
                                        'Orientación espacial (3)', default='0')
    indicador_proc19 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza representaciones de su imagen aunque aún no especifica los detalles.'), ('66', 'AVANZA: Incluye máximo tres detalles en la representación corporal.'), ('100', 'LOGRA:  En sus dibujos se evidencia la representación de su imagen con mayor definición de los detalles (ubicación del tronco, extremidades (brazos, piernas), orejas, nariz, pestañas o el interior de su cuerpo).')],
                                        'Imagen corporal', default='0')
    indicador_proc20 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Compara las características de su cuerpo con las de otros compañeros.'), ('66', 'AVANZA: Empieza a nombrar o representar las características que encuentra en su cuerpo.'), ('100', 'LOGRA: Identifica y compara algunas partes de su cuerpo, diferenciando sus características.')],
                                        'Concepto de cuerpo (1)', default='0')
    indicador_proc21 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora las posibilidades que le ofrece su cuerpo.'), ('66', 'AVANZA: Empieza realizar exploraciones para intentar superar obstáculos.'), ('100', 'LOGRA: A través de sus juegos encuentra nuevas posibilidades que le ofrece su cuerpo para resolver situaciones u obstáculos que se encuentran en su entorno. Por ejemplo colocarse en punta de pie para alcanzar objetos, saltar o trepar, dar botes para lograr un objetivo.')],
                                        'Concepto de cuerpo (2)', default='0')
    indicador_proc22 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Es consciente de los movimientos que puede realizar con su cuerpo.'), ('66', 'AVANZA: Explora otros movimientos que tienen mayor dificultad y realiza con su cuerpo.'), ('100', 'LOGRA: Experimenta movimientos que implican esfuerzos más exigentes como: sostenerse sobre un solo pie sin importar si es izquierdo o derecho, mantenerse de pie con los ojos cerrados, mantenerse sobre la punta de los pies, entre otros.')],
                                        'Conciencia corporal', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal',
                                   help='Corporal', group_operator=False, store=True)

    indicador_proc23 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Realiza cambios de velocidad en sus desplazamientos.'), ('66', 'AVANZA: Realiza juegos colectivos e individuales con diferentes tipos y tiempos de desplazamientos.'), ('100', 'LOGRA: Domina con mayor precisión su cuerpo completo ante la posibilidad de correr y frenar de manera inesperada o con movimientos que impliquen arrastre en diversas superficies.')],
                                        'Locomotoras (1)', help='Seleccione valor', default='0')
    indicador_proc24 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Mantiene el equilibrio al saltar.'), ('66', 'AVANZA: Realiza saltos de diferentes alturas.'), ('100', 'LOGRA: En los saltos se evidencia el uso de diferentes combinaciones como: adelante-atrás-derecha-izquierda, saltar en un pie avanzando, entre otros.')],
                                        'Locomotoras (2)', default='0')
    indicador_proc25 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por realizar juegos en donde combina el uso de su lateralidad.'), ('66', 'AVANZA: Se evidencia la preferencia por el uso de su lateralidad.'), ('100', 'LOGRA: En sus dinámicas cotidianas hace uso de su lateralidad (izquierda-derecha) incrementando la consciencia de esta noción.')],
                                        'Locomotoras (3)', default='0')
    indicador_proc26 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Manipula con mayor precisión objetos pequeños.'), ('66', 'AVANZA: Realiza acciones como: cortar, pintar, colorear empezando a tener mayor precisión del agarre del objeto.'), ('100', 'LOGRA: Utiliza movimientos precisos coordinando el dedo índice y pulgar para realizar acciones como: cortar, pintar, colorear, escribir, entre otros.')],
                                        'De manipulación (1)', default='0')
    indicador_proc27 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Lanza y golpea un balón pequeño levantando el brazo a la altura.'), ('66', 'AVANZA: Utiliza los objetos para rebotar, lanzar.'), ('100', 'LOGRA: Demuestra habilidad para lanzar y atrapar balones hacia una dirección y distancia especifica (por ejemplo atrapar después del rebote, lanzar hacia arriba y atraparla, encestar hacia arriba, en un cajón, entre otros).')],
                                        'De manipulación (2)', default='0')

    # DIMENSION CREATIVA
    indicador_proc28 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Se interesa por las diferentes situaciones que suceden en su entorno.'), ('66', 'AVANZA: Busca participar en la resolución de situaciones de su entorno.'), ('100', 'LOGRA: Busca diversas formas de resolver un problema encontrando múltiples soluciones a una misma situación.')],
                                        'Resolución de problemas', help='Seleccione valor', default='0')
    indicador_proc29 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Explora diferentes materiales y medios para comunicarse.'), ('66', 'AVANZA: Experimenta con medios y materiales diferentes formas de comunicarse.'), ('100', 'LOGRA: Establece formas de comunicación utilizando los diferentes lenguajes del arte (desde sus producciones plásticas, corporales, sonoras).')],
                                        'Expresión (1)', default='0')
    indicador_proc30 = fields.Selection([('0', 'NEI'), ('33', 'INICIA: Le da un significado a sus producciones.'), ('66', 'AVANZA: Busca dar a conocer el significado de sus producciones de diversas formas.'), ('100', 'LOGRA: Acompaña las diferentes producciones con el relato oral y escrito de lo representado.')],
                                        'Expresión (2)', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa',
                                   help='Creativa', group_operator=False, store=True)
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Prom general', group_operator=False, store=True)

    @api.model
    def create(self, vals):
        if vals['periodo'] != 'Diagnostico':
            for i in range(1, 31):
                indicador = "indicador_proc" + str(i)
                if vals[indicador] == '0':
                    raise UserError(
                        "La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        vals['name'] = (self.env['conectu_ninos.seg_investigadores'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(SegInvestigadores, self).create(vals)

        return seg

    def write(self, vals):
        if vals.get('periodo'):
            if vals['periodo'] != 'Diagnostico':
                for i in range(1, 31):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError(
                                "La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError(
                                "La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        else:
            if self.periodo != 'Diagnostico':
                for i in range(1, 31):
                    indicador = "indicador_proc" + str(i)
                    if vals.get(indicador):
                        if vals[indicador] == '0':
                            raise UserError(
                                "La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
                    else:
                        if self[indicador] == '0':
                            raise UserError(
                                "La opcion 'NEI' solo se utiliza en el informe de Diagnóstico. ({0})".format(self._fields[indicador].string))
        seg = super(SegInvestigadores, self).write(vals)

        return seg


class SegMadres(models.Model):
    _name = "conectu_ninos.seg_madres"
    _description = "Registro Seguimiento periodico Madres Gestantes"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_madres')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_madres'],
            'docs': self.env['conectu_ninos.seg_madres'].browse(docids)
        }

    name = fields.Char('N° del formulario')
    madre_seg_id = fields.Many2one('conectu_ninos.children', 'Madre en seguimiento',
                                   help='Informacion seguimiento de la gestante', readonly=True)
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='madre_seg_id.foto', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro aeioTU', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Many2one('conectu_centros.periodos', 'Periodo del grupo', store=True, readonly=True,)
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes del seguimiento', required=True)
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento', required=True)
    edad_gestacional = fields.Char('Edad gestacional')
    peso_usual = fields.Char('Peso usual')
    peso_actual = fields.Char('Peso actual')
    talla = fields.Char('Talla')

    aspectos = fields.Text('Aspectos relevantes')
    estrategias = fields.Text('Estrategías utilizadas')
    logros = fields.Text('Logros alcanzados')
    observacion = fields.Text('Observación y acuerdos con la gestante y familia')

    @api.model
    def create(self, vals):
        vals['name'] = self.env['conectu_ninos.seg_madres'].search_count([('madre_seg_id', '=', self.env.context.get('default_madre_seg_id'))]) + 1
        res = super(SegMadres, self).create(vals)

        return res


## Modificar aqui :D

class seg_ninos1224(models.Model):
    _name = "conectu_ninos.seg_ninos1224"
    _description = "Registro Seguimiento periodico Nivel Soñadores 12-24 Meses"
    _rec_name = 'name'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_ninos1224')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.seg_ninos1224'],
            'docs': self.env['conectu_ninos.seg_ninos1224'].browse(docids)
        }

    @api.depends(
    'indicador_cog_1_1', 'indicador_cog_1_2', 'indicador_cog_1_3',
    'indicador_cog_2_1', 'indicador_cog_2_2', 'indicador_cog_2_3', 'indicador_cog_2_4','indicador_cog_2_5','indicador_cog_2_6','indicador_cog_2_7',
    'indicador_cog_3_1', 'indicador_cog_3_2', 'indicador_cog_3_3',
    'indicador_cog_4_1', 
    'indicador_cog_5_1', 'indicador_cog_5_2', 'indicador_cog_5_3',
    'indicador_cog_6_1', 'indicador_cog_6_2', 'indicador_cog_6_3',

    'indicador_com_1_1', 'indicador_com_1_2', 'indicador_com_1_3', 
    'indicador_com_2_1', 
    'indicador_com_3_1', 'indicador_com_3_2', 'indicador_com_3_3', 
    'indicador_com_4_1', 'indicador_com_4_2', 
    'indicador_com_5_1',

    'indicador_corp_1_1', 'indicador_corp_1_2', 'indicador_corp_1_3', 'indicador_corp_1_4', 
    'indicador_corp_2_1', 'indicador_corp_2_2', 'indicador_corp_2_3',

    'indicador_crea_1_1',

    'indicador_socio_1_1', 'indicador_socio_1_2', 'indicador_socio_1_3', 
    'indicador_socio_2_1', 'indicador_socio_2_2', 'indicador_socio_2_3','indicador_socio_2_4', 'indicador_socio_2_5', 'indicador_socio_2_6', 
    'indicador_socio_3_1', 'indicador_socio_3_2', 'indicador_socio_3_3', 
    'indicador_socio_4_1', 'indicador_socio_4_2'

    
    
        )
    def _calcula_cognitiva(self):
        for rec in self:
            # Cognitiva (18)
            rec.prom_cognitiva = (
                (int(rec.indicador_cog_1_1) + int(rec.indicador_cog_1_2) + int(rec.indicador_cog_1_3) +
                int(rec.indicador_cog_2_1) + int(rec.indicador_cog_2_2) + int(rec.indicador_cog_2_3) + int(rec.indicador_cog_2_4) +
                int(rec.indicador_cog_2_5) + int(rec.indicador_cog_2_6) + int(rec.indicador_cog_2_7) +
                int(rec.indicador_cog_3_1) + int(rec.indicador_cog_3_2) + int(rec.indicador_cog_3_3) +
                int(rec.indicador_cog_4_1) +
                int(rec.indicador_cog_5_1) + int(rec.indicador_cog_5_2) + int(rec.indicador_cog_5_3) +
                int(rec.indicador_cog_6_1) + int(rec.indicador_cog_6_2) + int(rec.indicador_cog_6_3))
                / 20
            )

            # Comunicativa (10)
            rec.prom_comunicativa = (
                (int(rec.indicador_com_1_1) + int(rec.indicador_com_1_2) + int(rec.indicador_com_1_3) +
                int(rec.indicador_com_2_1) +
                int(rec.indicador_com_3_1) + int(rec.indicador_com_3_2) + int(rec.indicador_com_3_3) +
                int(rec.indicador_com_4_1) + int(rec.indicador_com_4_2) + int(rec.indicador_com_5_1))
                / 10
            )

            # Corporal (7)
            rec.prom_corporal = (
                (int(rec.indicador_corp_1_1) + int(rec.indicador_corp_1_2) +
                int(rec.indicador_corp_1_3) + int(rec.indicador_corp_1_4) +
                int(rec.indicador_corp_2_1) + int(rec.indicador_corp_2_2) +
                int(rec.indicador_corp_2_3))
                / 7
            )

            # Creativa (1)
            rec.prom_creativa = (int(rec.indicador_crea_1_1) / 1)

            # Socioafectiva (14)
            rec.prom_socioafectiva = (
                (int(rec.indicador_socio_1_1) + int(rec.indicador_socio_1_2) + int(rec.indicador_socio_1_3) +
                int(rec.indicador_socio_2_1) + int(rec.indicador_socio_2_2) + int(rec.indicador_socio_2_3) +
                int(rec.indicador_socio_2_4) + int(rec.indicador_socio_2_5) + int(rec.indicador_socio_2_6) +
                int(rec.indicador_socio_3_1) + int(rec.indicador_socio_3_2) + int(rec.indicador_socio_3_3) +
                int(rec.indicador_socio_4_1) + int(rec.indicador_socio_4_2))
                / 14
            )

            # Promedio general (5 dimensiones)
            rec.prom_general = (
                rec.prom_cognitiva +
                rec.prom_comunicativa +
                rec.prom_corporal +
                rec.prom_creativa +
                rec.prom_socioafectiva
            ) / 5

    name = fields.Char('N° del formulario')
    nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                  help='Informacion seguimiento del niño')
    foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
    nombre_nino = fields.Char(string='Nombre completo', readonly=True)
    edad = fields.Char(string='Edad', readonly=True, store=True)
    centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
    grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
    fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
    periodo = fields.Selection(
        [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
        'Periodo', required=True)
    fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                    required=True)
    mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

    plotly_chart = fields.Text('Chart', compute="_compute_chart")

    def _compute_chart(self):
        for rec in self:
            df = pd.DataFrame(dict(
                r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                   rec.prom_creativa],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            fig = px.line_polar(df, r='r', theta='theta', line_close=True)
            fig.update_traces(fill='toself', line_color='#9FBF2C',)
            rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    SELEC_LOGROS = [
        ('0', 'En etapa inicial de desarrollo'),
        ('33', 'En proceso de consolidación'),
        ('66', 'Mayormente consolidado'),
        ('100', 'Consolidado'),
        ]
        

    # DIMENSION COGNITIVA/ Clasificación y relaciones
    indicador_cog_1_1 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (1)', default='0')
    indicador_cog_1_2 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (2)', default='0')
    indicador_cog_1_3 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (3)', default='0')
    # DIMENSION COGNITIVA/ Exploración, atención y memoria
    indicador_cog_2_1 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (1)', default='0')
    indicador_cog_2_2 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (2)', default='0')
    indicador_cog_2_3 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (3)', default='0')
    indicador_cog_2_4 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (4)', default='0')
    indicador_cog_2_5 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (5)', default='0')
    indicador_cog_2_6 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (6)', default='0')
    indicador_cog_2_7 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (7)', default='0')

    observaciones_cognitiva = fields.Text(string='Observación Maestros:')
    prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

   # DIMENSION COGNITIVA/ Orientación espacial temporal

    indicador_cog_3_1 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (1)', default='0')
    indicador_cog_3_2 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (2)', default='0')
    indicador_cog_3_3 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (3)', default='0')

    # DIMENSION COGNITIVA/ Pensamiento simbólico
    
    indicador_cog_4_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico', default='0')

    # DIMENSION COGNITIVA/ Razonamiento Lógico - Matemático
    indicador_cog_5_1 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (1)', default='0')
    indicador_cog_5_2 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (2)', default='0')
    indicador_cog_5_3 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (3)', default='0')
    # DIMENSION COGNITIVA/ Resolución de problemas
    indicador_cog_6_1 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (1)', default='0')
    indicador_cog_6_2 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (2)', default='0')
    indicador_cog_6_3 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (3)', default='0')


    # DIMENSION Comunicativa
    indicador_com_1_1 = fields.Selection(SELEC_LOGROS, ' Alfabetización emergente (1)', default='0')
    indicador_com_1_2 = fields.Selection(SELEC_LOGROS, ' Alfabetización emergente (2)', default='0')
    indicador_com_1_3 = fields.Selection(SELEC_LOGROS, ' Alfabetización emergente (3)', default='0')

    indicador_com_2_1 = fields.Selection(SELEC_LOGROS, ' Comunicación no verbal y multimodal (1)', default='0')

    indicador_com_3_1 = fields.Selection(SELEC_LOGROS, ' Lenguaje expresivo (1)', default='0')
    indicador_com_3_2 = fields.Selection(SELEC_LOGROS, ' Lenguaje expresivo (2)', default='0')
    indicador_com_3_3 = fields.Selection(SELEC_LOGROS, ' Lenguaje expresivo (3)', default='0')

    indicador_com_4_1 = fields.Selection(SELEC_LOGROS, ' Lenguaje receptivo (1)', default='0')
    indicador_com_4_2 = fields.Selection(SELEC_LOGROS, ' Lenguaje receptivo (2)', default='0')
    indicador_com_5_1 = fields.Selection(SELEC_LOGROS, ' Comunicativa (1)', default='0')

    observaciones_comunicativa = fields.Text(string='Observación Maestros:')
    prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)
    # DIMENSION Corporal
    indicador_corp_1_1 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (1)', default='0')
    indicador_corp_1_2 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (2)', default='0')
    indicador_corp_1_3 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (3)', default='0')
    indicador_corp_1_4 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (4)', default='0')

    indicador_corp_2_1 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (1)', default='0')
    indicador_corp_2_2 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (2)', default='0')
    indicador_corp_2_3 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (3)', default='0')

    observaciones_corporal = fields.Text(string='Observación Maestros:')
    prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

    # DIMENSION CREATIVA
    indicador_crea_1_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente', default='0')

    observaciones_creativa = fields.Text(string='Observación Maestros:')
    prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)

    # DIMENSION SOCIOAFECTIVA
    indicador_socio_1_1 = fields.Selection(SELEC_LOGROS, 'Emocional (1)', default='0')
    indicador_socio_1_2 = fields.Selection(SELEC_LOGROS, 'Emocional (2)', default='0')
    indicador_socio_1_3 = fields.Selection(SELEC_LOGROS, 'Emocional (3)', default='0')

    indicador_socio_2_1 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (1)', default='0')
    indicador_socio_2_2 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (2)', default='0')
    indicador_socio_2_3 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (3)', default='0')
    indicador_socio_2_4 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (4)', default='0')
    indicador_socio_2_5 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (5)', default='0')
    indicador_socio_2_6 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (6)', default='0')

    indicador_socio_3_1 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (1)', default='0')
    indicador_socio_3_2 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (2)', default='0')
    indicador_socio_3_3 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (3)', default='0')

    indicador_socio_4_1 = fields.Selection(SELEC_LOGROS, 'Vínculos (1)', default='0')
    indicador_socio_4_2 = fields.Selection(SELEC_LOGROS, 'Vínculos (2)', default='0')

    observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
    prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

    
    prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

    @api.model

    def create(self, vals):
        # Eliminar la validación que revisa el valor de 'indicador_procX'
        vals['name'] = (self.env['conectu_ninos.seg_ninos1224'].search_count(
            [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
        seg = super(seg_ninos1224, self).create(vals)
        return seg
    
    def write(self, vals):
    # Eliminar la validación que revisa el valor de 'indicador_procX'
        seg = super(seg_ninos1224, self).write(vals)
        return seg
##Fin seg_ninos1224


##Codigos seg_ninos0203
class seg_ninos0203(models.Model):
        _name = "conectu_ninos.seg_ninos0203"
        _description = "Registro Seguimiento periodico Nivel 2 años a 2 años y 11 meses"
        _rec_name = 'name'

        def _get_report_values(self, docids, data=None):
            report_obj = self.env['ir.actions.report']
            report = report_obj._get_report_from_name('conectu_ninos.report_seg_ninos0203')
            return {
                'doc_ids': docids,
                'doc_model': self.env['conectu_ninos.seg_ninos0203'],
                'docs': self.env['conectu_ninos.seg_ninos0203'].browse(docids)
            }

        @api.depends(
        # --- COGNITIVO ---
    'indicador_cog_1_1','indicador_cog_1_2','indicador_cog_1_3',
    'indicador_cog_2_1','indicador_cog_2_2','indicador_cog_2_3','indicador_cog_2_4',
    'indicador_cog_3_1','indicador_cog_3_2','indicador_cog_3_3',
    'indicador_cog_4_1','indicador_cog_4_2','indicador_cog_4_3',
    'indicador_cog_5_1','indicador_cog_5_2','indicador_cog_5_3',
    'indicador_cog_6_1','indicador_cog_6_2','indicador_cog_6_3',

    # --- COMUNICACIÓN ---
    'indicador_com_1_1','indicador_com_1_2','indicador_com_1_3',
    'indicador_com_2_1',
    'indicador_com_3_1','indicador_com_3_2','indicador_com_3_3',
    'indicador_com_4_1','indicador_com_4_2','indicador_com_4_3',

    # --- SOCIOEMOCIONAL ---
    # Emocional
    'indicador_socio_1_1','indicador_socio_1_2','indicador_socio_1_3',
    # Identidad y autonomía
    'indicador_socio_2_1','indicador_socio_2_2','indicador_socio_2_3','indicador_socio_2_4',
    # Social-interpersonal
    'indicador_socio_3_1','indicador_socio_3_2','indicador_socio_3_3',
    # Vínculos
    'indicador_socio_4_1','indicador_socio_4_2','indicador_socio_4_3',

    # --- CORPORAL ---
    # Motricidad fina
    'indicador_corp_1_1','indicador_corp_1_2','indicador_corp_1_3','indicador_corp_1_4',
    # Motricidad gruesa
    'indicador_corp_2_1','indicador_corp_2_2','indicador_corp_2_3','indicador_corp_2_4',

    # --- CREATIVIDAD ---
    'indicador_crea_1_1','indicador_crea_1_2','indicador_crea_1_3',
    'indicador_crea_2_1','indicador_crea_2_2','indicador_crea_2_3',


        
        
            )
        def _calcula_cognitiva(self):
            for rec in self:

                # =========================
                # Cognitiva (19 indicadores)
                # =========================
                rec.prom_cognitiva = (
                    int(rec.indicador_cog_1_1) + int(rec.indicador_cog_1_2) + int(rec.indicador_cog_1_3) +
                    int(rec.indicador_cog_2_1) + int(rec.indicador_cog_2_2) + int(rec.indicador_cog_2_3) + int(rec.indicador_cog_2_4) +
                    int(rec.indicador_cog_3_1) + int(rec.indicador_cog_3_2) + int(rec.indicador_cog_3_3) +
                    int(rec.indicador_cog_4_1) + int(rec.indicador_cog_4_2) + int(rec.indicador_cog_4_3) +
                    int(rec.indicador_cog_5_1) + int(rec.indicador_cog_5_2) + int(rec.indicador_cog_5_3) +
                    int(rec.indicador_cog_6_1) + int(rec.indicador_cog_6_2) + int(rec.indicador_cog_6_3)
                ) / 19.0


                # =========================
                # Comunicativa (10 indicadores)
                # =========================
                rec.prom_comunicativa = (
                    int(rec.indicador_com_1_1) + int(rec.indicador_com_1_2) + int(rec.indicador_com_1_3) +
                    int(rec.indicador_com_2_1) +
                    int(rec.indicador_com_3_1) + int(rec.indicador_com_3_2) + int(rec.indicador_com_3_3) +
                    int(rec.indicador_com_4_1) + int(rec.indicador_com_4_2) + int(rec.indicador_com_4_3)
                ) / 10.0


                # =========================
                # Corporal (8 indicadores)
                # =========================
                rec.prom_corporal = (
                    int(rec.indicador_corp_1_1) + int(rec.indicador_corp_1_2) +
                    int(rec.indicador_corp_1_3) + int(rec.indicador_corp_1_4) +
                    int(rec.indicador_corp_2_1) + int(rec.indicador_corp_2_2) +
                    int(rec.indicador_corp_2_3) + int(rec.indicador_corp_2_4)
                ) / 8.0


                # =========================
                # Creativa (6 indicadores)
                # =========================
                rec.prom_creativa = (
                    int(rec.indicador_crea_1_1) + int(rec.indicador_crea_1_2) + int(rec.indicador_crea_1_3) +
                    int(rec.indicador_crea_2_1) + int(rec.indicador_crea_2_2) + int(rec.indicador_crea_2_3)
                ) / 6.0


                # =========================
                # Socioafectiva (14 indicadores)
                # =========================
                rec.prom_socioafectiva = (
                    # Emocional
                    int(rec.indicador_socio_1_1 or 0) +
                    int(rec.indicador_socio_1_2 or 0) +
                    int(rec.indicador_socio_1_3 or 0) +

                    # Identidad y autonomía
                    int(rec.indicador_socio_2_1 or 0) +
                    int(rec.indicador_socio_2_2 or 0) +
                    int(rec.indicador_socio_2_3 or 0) +
                    int(rec.indicador_socio_2_4 or 0) +

                    # Social-interpersonal
                    int(rec.indicador_socio_3_1 or 0) +
                    int(rec.indicador_socio_3_2 or 0) +
                    int(rec.indicador_socio_3_3 or 0) +

                    # Vínculos
                    int(rec.indicador_socio_4_1 or 0) +
                    int(rec.indicador_socio_4_2 or 0) +
                    int(rec.indicador_socio_4_3 or 0)
                ) / 13.0


                # =========================
                # Promedio general (5 dimensiones)
                # =========================
                rec.prom_general = (
                    rec.prom_cognitiva +
                    rec.prom_comunicativa +
                    rec.prom_corporal +
                    rec.prom_creativa +
                    rec.prom_socioafectiva
                ) / 5.0
        name = fields.Char('N° del formulario')
        nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                    help='Informacion seguimiento del niño')
        foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
        nombre_nino = fields.Char(string='Nombre completo', readonly=True)
        edad = fields.Char(string='Edad', readonly=True, store=True)
        centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
        grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
        maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
        maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
        fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
        periodo = fields.Selection(
            [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
            'Periodo', required=True)
        fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                        required=True)
        mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

        plotly_chart = fields.Text('Chart', compute="_compute_chart")

        def _compute_chart(self):
            for rec in self:
                df = pd.DataFrame(dict(
                    r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                    rec.prom_creativa],
                    theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                        'Corporal', 'Creativa']))
                fig = px.line_polar(df, r='r', theta='theta', line_close=True)
                fig.update_traces(fill='toself', line_color='#9FBF2C',)
                rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # Bloque 1 — Clasificación y relaciones
        
        SELEC_LOGROS = [
        ('0', 'En etapa inicial de desarrollo'),
        ('33', 'En proceso de consolidación'),
        ('66', 'Mayormente consolidado'),
        ('100', 'Consolidado'),
        ]
        indicador_cog_1_1 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (1)', default='0')
        indicador_cog_1_2 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (2)', default='0')
        indicador_cog_1_3 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (3)', default='0')

        indicador_cog_2_1 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (1)', default='0')
        indicador_cog_2_2 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (2)', default='0')
        indicador_cog_2_3 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (3)', default='0')
        indicador_cog_2_4 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (4)', default='0')

        indicador_cog_3_1 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (1)', default='0')
        indicador_cog_3_2 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (2)', default='0')
        indicador_cog_3_3 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (3)', default='0')

        indicador_cog_4_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (1)', default='0')
        indicador_cog_4_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (2)', default='0')
        indicador_cog_4_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (3)', default='0')

        indicador_cog_5_1 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (1)', default='0')
        indicador_cog_5_2 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (2)', default='0')
        indicador_cog_5_3 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (3)', default='0')

        indicador_cog_6_1 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (1)', default='0')
        indicador_cog_6_2 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (2)', default='0')
        indicador_cog_6_3 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (3)', default='0')

        observaciones_cognitiva = fields.Text(string='Observación Maestros:')
        prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION comunicativa Orientación espacial temporal
        indicador_com_1_1 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (1)', default='0')
        indicador_com_1_2 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (2)', default='0')
        indicador_com_1_3 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (3)', default='0')

        indicador_com_2_1 = fields.Selection(SELEC_LOGROS, 'Comunicación no verbal y multimodal (1)', default='0')

        indicador_com_3_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (1)', default='0')
        indicador_com_3_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (2)', default='0')
        indicador_com_3_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (3)', default='0')

        indicador_com_4_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (1)', default='0')
        indicador_com_4_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (2)', default='0')
        indicador_com_4_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (3)', default='0')
    
        observaciones_comunicativa = fields.Text(string='Observación Maestros:')
        prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

        # DIMENSION socio afecttiva
        # --- Emocional ---
        indicador_socio_1_1 = fields.Selection(SELEC_LOGROS, 'Emocional (1)', default='0')
        indicador_socio_1_2 = fields.Selection(SELEC_LOGROS, 'Emocional (2)', default='0')
        indicador_socio_1_3 = fields.Selection(SELEC_LOGROS, 'Emocional (3)', default='0')
        

        # --- Identidad y autonomía ---
        indicador_socio_2_1 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (1)', default='0')
        indicador_socio_2_2 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (2)', default='0')
        indicador_socio_2_3 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (3)', default='0')
        indicador_socio_2_4 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (4)', default='0')

        # --- Social-interpersonal ---
        indicador_socio_3_1 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (1)', default='0')
        indicador_socio_3_2 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (2)', default='0')
        indicador_socio_3_3 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (3)', default='0')

        # --- Vínculos ---
        indicador_socio_4_1 = fields.Selection(SELEC_LOGROS, 'Vínculos (1)', default='0')
        indicador_socio_4_2 = fields.Selection(SELEC_LOGROS, 'Vínculos (2)', default='0')
        indicador_socio_4_3 = fields.Selection(SELEC_LOGROS, 'Vínculos (3)', default='0')

        
        observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
        prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

        # DIMENSION corporal
        # --- Motricidad fina ---
        indicador_corp_1_1 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (1)', default='0')
        indicador_corp_1_2 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (2)', default='0')
        indicador_corp_1_3 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (3)', default='0')
        indicador_corp_1_4 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (4)', default='0')

        # --- Motricidad gruesa ---
        indicador_corp_2_1 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (1)', default='0')
        indicador_corp_2_2 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (2)', default='0')
        indicador_corp_2_3 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (3)', default='0')
        indicador_corp_2_4 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (4)', default='0')
            

        observaciones_corporal = fields.Text(string='Observación Maestros:')
        prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

        # DIMENSION CREATIVA
        indicador_crea_1_1 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (1)', default='0')
        indicador_crea_1_2 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (2)', default='0')
        indicador_crea_1_3 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (3)', default='0')

        indicador_crea_2_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (1)', default='0')
        indicador_crea_2_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (2)', default='0')
        indicador_crea_2_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (3)', default='0')
        
        observaciones_creativa = fields.Text(string='Observación Maestros:')
        prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)

        prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

        
        @api.model

        def create(self, vals):
            # Eliminar la validación que revisa el valor de 'indicador_procX'
            vals['name'] = (self.env['conectu_ninos.seg_ninos0203'].search_count(
                [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
            seg = super(seg_ninos0203, self).create(vals)
            return seg
        
        def write(self, vals):
        # Eliminar la validación que revisa el valor de 'indicador_procX'
            seg = super(seg_ninos0203, self).write(vals)
            return seg
        # fin 
        

class seg_ninos0304(models.Model):
        _name = "conectu_ninos.seg_ninos0304"
        _description = "Registro Seguimiento periodico Nivel 3 años a 3 años y 11 meses"
        _rec_name = 'name'

        def _get_report_values(self, docids, data=None):
            report_obj = self.env['ir.actions.report']
            report = report_obj._get_report_from_name('conectu_ninos.report_seg_ninos0304')
            return {
                'doc_ids': docids,
                'doc_model': self.env['conectu_ninos.seg_ninos0304'],
                'docs': self.env['conectu_ninos.seg_ninos0304'].browse(docids)
            }

        @api.depends(
        'indicador_cog_1_2','indicador_cog_1_1','indicador_cog_1_3','indicador_cog_1_4',
        'indicador_cog_2_1','indicador_cog_2_2','indicador_cog_2_3','indicador_cog_2_4',
        'indicador_cog_3_1','indicador_cog_3_2','indicador_cog_3_3','indicador_cog_3_4',
        'indicador_cog_4_3','indicador_cog_4_1','indicador_cog_4_2','indicador_cog_5_1','indicador_cog_5_2',
        'indicador_cog_5_3','indicador_cog_5_4','indicador_cog_5_5',
        'indicador_cog_6_2','indicador_cog_6_3','indicador_cog_6_1',

        'indicador_com_1_3','indicador_com_1_1','indicador_com_1_2','indicador_com_1_4',
        'indicador_com_2_1','indicador_com_2_2',
        'indicador_com_3_3',
        'indicador_com_3_1','indicador_com_3_2','indicador_com_4_2','indicador_com_4_1','indicador_com_4_3',

        'indicador_soc_1_1','indicador_soc_1_2','indicador_soc_1_3','indicador_soc_1_4',
        'indicador_soc_2_1','indicador_soc_2_2','indicador_soc_2_3','indicador_soc_2_4',
        'indicador_soc_3_1',
        'indicador_soc_4_1','indicador_soc_3_6','indicador_soc_3_4','indicador_soc_3_5','indicador_soc_3_3','indicador_soc_3_2',

        'indicador_corp_2_2','indicador_corp_2_1','indicador_corp_1_3','indicador_corp_1_1','indicador_corp_2_4','indicador_corp_1_4','indicador_corp_1_5',
        'indicador_corp_2_3','indicador_corp_1_2','indicador_corp_2_5',
        'indicador_crea_1_1','indicador_crea_1_2','indicador_crea_1_3','indicador_crea_2_1','indicador_crea_2_2','indicador_crea_2_3'


        
        
            )
        def _calcula_cognitiva(self):
            for rec in self:
            # Cognitiva (23)
            
                rec.prom_cognitiva = ((
                        int(rec.indicador_cog_1_2) + int(rec.indicador_cog_1_1) +
                        int(rec.indicador_cog_1_3) +int(rec.indicador_cog_1_4)+ int(rec.indicador_cog_2_1) +
                        int(rec.indicador_cog_2_2) +int(rec.indicador_cog_2_3) +
                        int(rec.indicador_cog_2_4) +int(rec.indicador_cog_3_1) +
                        int(rec.indicador_cog_3_2) +int(rec.indicador_cog_3_3) +int(rec.indicador_cog_3_4) +
                        int(rec.indicador_cog_4_3) +int(rec.indicador_cog_4_1) +
                        int(rec.indicador_cog_4_2) +int(rec.indicador_cog_5_2) +
                        int(rec.indicador_cog_5_3) +int(rec.indicador_cog_5_1) + int(rec.indicador_cog_5_4) + int(rec.indicador_cog_5_5) +  
                        int(rec.indicador_cog_6_2) +int(rec.indicador_cog_6_3) + int(rec.indicador_cog_6_1)
                    ) / 23)

                
    
            # Comunicativa (13)
                rec.prom_comunicativa = ((
                    
                int(rec.indicador_com_1_1) +
                int(rec.indicador_com_1_4) +int(rec.indicador_com_1_2) + int(rec.indicador_com_1_3) + int(rec.indicador_com_2_1) + int(rec.indicador_com_2_2)+
                int(rec.indicador_com_3_1) + int(rec.indicador_com_3_2) + int(rec.indicador_com_3_3) +
                int(rec.indicador_com_4_1) + int(rec.indicador_com_4_2) + int(rec.indicador_com_4_3)

                ) / 13)
        
            # Corporal (7)
                rec.prom_corporal = ((
                int(rec.indicador_corp_1_1) + int(rec.indicador_corp_1_2) + int(rec.indicador_corp_1_3) +
                int(rec.indicador_corp_1_4) + int(rec.indicador_corp_1_5) + int(rec.indicador_corp_2_1) + int(rec.indicador_corp_2_2) +
                int(rec.indicador_corp_2_3) + int(rec.indicador_corp_2_4) + int(rec.indicador_corp_2_5)

                ) / 10)
    
            # Creativa (1)
                rec.prom_creativa = ((
                int(rec.indicador_crea_1_1) +int(rec.indicador_crea_1_2) +int(rec.indicador_crea_1_3) +
                int(rec.indicador_crea_2_1) +int(rec.indicador_crea_2_2) +int(rec.indicador_crea_2_3)
                ) / 6)

    
            # Socioafectiva (15)
                rec.prom_socioafectiva = ((
                    
                int(rec.indicador_soc_1_1) +
                int(rec.indicador_soc_1_2 ) + int(rec.indicador_soc_1_3 ) +
                int(rec.indicador_soc_1_4 ) + int(rec.indicador_soc_2_1 ) +
                int(rec.indicador_soc_2_2 ) + int(rec.indicador_soc_2_3 ) +
                int(rec.indicador_soc_2_4 ) + int(rec.indicador_soc_3_1 ) +
                int(rec.indicador_soc_3_2 ) + int(rec.indicador_soc_3_3 ) +
                int(rec.indicador_soc_3_4 ) + int(rec.indicador_soc_3_5 ) + 
                int(rec.indicador_soc_3_6 ) + int(rec.indicador_soc_4_1 )

                ) / 15)
    
            
            # Promedio general (5 dimensiones)
                rec.prom_general = (
                    (rec.prom_cognitiva +
                    rec.prom_comunicativa +
                    rec.prom_corporal +
                    rec.prom_creativa +
                    rec.prom_socioafectiva)
                                / 5)
            
        name = fields.Char('N° del formulario')
        nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                    help='Informacion seguimiento del niño')
        foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
        nombre_nino = fields.Char(string='Nombre completo', readonly=True)
        edad = fields.Char(string='Edad', readonly=True, store=True)
        centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
        grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
        maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
        maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
        fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
        periodo = fields.Selection(
            [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
            'Periodo', required=True)
        fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                        required=True)
        mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

        plotly_chart = fields.Text('Chart', compute="_compute_chart")

        def _compute_chart(self):
            for rec in self:
                df = pd.DataFrame(dict(
                    r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                    rec.prom_creativa],
                    theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                        'Corporal', 'Creativa']))
                fig = px.line_polar(df, r='r', theta='theta', line_close=True)
                fig.update_traces(fill='toself', line_color='#9FBF2C',)
                rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # Bloque 1 — Clasificación y relaciones
        
        SELEC_LOGROS = [
        ('0', 'En etapa inicial de desarrollo'),
        ('33', 'En proceso de consolidación'),
        ('66', 'Mayormente consolidado'),
        ('100', 'Consolidado'),
        ]
        indicador_cog_1_2 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (1)', default='0')
        indicador_cog_1_1 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (2)', default='0')
        indicador_cog_1_3 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (3)', default='0')
        indicador_cog_1_4 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (4)', default='0')

        indicador_cog_2_1 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (1)', default='0')
        indicador_cog_2_2 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (2)', default='0')
        indicador_cog_2_3 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (3)', default='0')
        indicador_cog_2_4 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (4)', default='0')

        indicador_cog_3_1 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (1)', default='0')
        indicador_cog_3_2 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (2)', default='0')
        indicador_cog_3_3 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (3)', default='0')
        indicador_cog_3_4 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (4)', default='0')

        indicador_cog_4_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (1)', default='0')
        indicador_cog_4_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (2)', default='0')
        indicador_cog_4_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (3)', default='0')

        indicador_cog_5_1 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (1)', default='0')
        indicador_cog_5_2 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (2)', default='0')
        indicador_cog_5_3 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (3)', default='0')
        indicador_cog_5_4 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (4)', default='0')
        indicador_cog_5_5 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (5)', default='0')

        indicador_cog_6_2 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (1)', default='0')
        indicador_cog_6_3 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (2)', default='0')
        indicador_cog_6_1 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (3)', default='0')

        observaciones_cognitiva = fields.Text(string='Observación Maestros:')
        prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION comunicativa Orientación espacial temporal
        indicador_com_1_3 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (1)', default='0')
        indicador_com_1_1 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (2)', default='0')
        indicador_com_1_2 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (3)', default='0')
        indicador_com_1_4 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (4)', default='0')
        indicador_com_1_5 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (5)', default='0')

        indicador_com_2_1 = fields.Selection(SELEC_LOGROS, 'Comunicación no verbal y multimodal (1)', default='0')
        indicador_com_2_2 = fields.Selection(SELEC_LOGROS, 'Comunicación no verbal y multimodal (2)', default='0')

        indicador_com_3_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (1)', default='0')
        indicador_com_3_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (2)', default='0')
        indicador_com_3_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (3)', default='0')

        indicador_com_4_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (1)', default='0')
        indicador_com_4_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (2)', default='0')
        indicador_com_4_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (3)', default='0')
    
        observaciones_comunicativa = fields.Text(string='Observación Maestros:')
        prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

        # DIMENSION socio afecttiva
        indicador_soc_2_2 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (1)', default='0')
        indicador_soc_2_3 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (2)', default='0')
        indicador_soc_2_1 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (3)', default='0')
        indicador_soc_2_4 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (4)', default='0')  

        indicador_soc_1_1 = fields.Selection(SELEC_LOGROS, 'Emocional (1)', default='0')
        indicador_soc_1_2 = fields.Selection(SELEC_LOGROS, 'Emocional (2)', default='0')
        indicador_soc_1_3 = fields.Selection(SELEC_LOGROS, 'Emocional (3)', default='0')
        indicador_soc_1_4 = fields.Selection(SELEC_LOGROS, 'Emocional (4)', default='0')

        indicador_soc_3_1 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (1)', default='0')
        indicador_soc_3_2 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (2)', default='0')
        indicador_soc_3_3 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (3)', default='0')
        indicador_soc_3_4 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (4)', default='0')   
        indicador_soc_3_5 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (5)', default='0')
        indicador_soc_3_6 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (1)', default='0')
        

        indicador_soc_4_1 = fields.Selection(SELEC_LOGROS, 'Vínculos (1)', default='0')

        
        observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
        prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

        # DIMENSION corporal
        indicador_corp_1_1 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (1)', default='0')
        indicador_corp_1_2 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (2)', default='0')
        indicador_corp_1_3 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (3)', default='0')
        indicador_corp_1_4 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (4)', default='0')
        indicador_corp_1_5 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (5)', default='0')

        indicador_corp_2_1 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (1)', default='0')
        indicador_corp_2_2 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (2)', default='0')
        indicador_corp_2_3 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (3)', default='0')
        indicador_corp_2_4 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (4)', default='0')
        indicador_corp_2_5 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (5)', default='0')
            

        observaciones_corporal = fields.Text(string='Observación Maestros:')
        prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

        # DIMENSION CREATIVA
        indicador_crea_1_1 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (1)', default='0')
        indicador_crea_1_2 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (2)', default='0')
        indicador_crea_1_3 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (3)', default='0')

        indicador_crea_2_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (1)', default='0')
        indicador_crea_2_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (2)', default='0')
        indicador_crea_2_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (3)', default='0')
        
        observaciones_creativa = fields.Text(string='Observación Maestros:')
        prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)

        prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

        
        @api.model

        def create(self, vals):
            # Eliminar la validación que revisa el valor de 'indicador_procX'
            vals['name'] = (self.env['conectu_ninos.seg_ninos0304'].search_count(
                [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
            seg = super(seg_ninos0304, self).create(vals)
            return seg
        
        def write(self, vals):
        # Eliminar la validación que revisa el valor de 'indicador_procX'
            seg = super(seg_ninos0304, self).write(vals)
            return seg
        # fin ninos0304

    
class seg_ninos0405(models.Model):
        _name = "conectu_ninos.seg_ninos0405"
        _description = "Registro Seguimiento periodico Nivel 4 años a 5 años"
        _rec_name = 'name'

        def _get_report_values(self, docids, data=None):
            report_obj = self.env['ir.actions.report']
            report = report_obj._get_report_from_name('conectu_ninos.report_seg_ninos0405')
            return {
                'doc_ids': docids,
                'doc_model': self.env['conectu_ninos.seg_ninos0405'],
                'docs': self.env['conectu_ninos.seg_ninos0405'].browse(docids)
            }

        @api.depends(
        'indicador_cog_1_2','indicador_cog_1_1','indicador_cog_1_3',
        'indicador_cog_2_1','indicador_cog_2_2','indicador_cog_2_3',
        'indicador_cog_3_1','indicador_cog_3_2','indicador_cog_3_3','indicador_cog_3_4',
        'indicador_cog_4_3','indicador_cog_4_1','indicador_cog_4_2','indicador_cog_4_4',
        'indicador_cog_5_1','indicador_cog_5_2',
        'indicador_cog_5_3','indicador_cog_5_4','indicador_cog_5_5','indicador_cog_5_6',
        'indicador_cog_6_2','indicador_cog_6_3','indicador_cog_6_1',

        'indicador_com_1_3','indicador_com_1_1','indicador_com_1_2','indicador_com_1_4',
        'indicador_com_2_1','indicador_com_2_2',
        'indicador_com_3_1','indicador_com_3_2','indicador_com_3_3',
        'indicador_com_4_2','indicador_com_4_1','indicador_com_4_3',

        'indicador_soc_1_1','indicador_soc_1_2','indicador_soc_1_3','indicador_soc_1_4',
        'indicador_soc_2_1','indicador_soc_2_2','indicador_soc_2_3','indicador_soc_2_4',
        'indicador_soc_3_1',
        'indicador_soc_4_1','indicador_soc_3_4','indicador_soc_3_5','indicador_soc_3_3','indicador_soc_3_2',

        'indicador_corp_2_2','indicador_corp_2_1','indicador_corp_1_3','indicador_corp_1_1','indicador_corp_2_4','indicador_corp_1_4','indicador_corp_1_5',
        'indicador_corp_2_3','indicador_corp_1_2','indicador_corp_2_5',

        'indicador_crea_1_1','indicador_crea_1_2','indicador_crea_1_3',
        'indicador_crea_2_1','indicador_crea_2_2','indicador_crea_2_3'


        
        
            )
        def _calcula_cognitiva(self):
            for rec in self:
            # Cognitiva (23)
            
                rec.prom_cognitiva = ((
                        int(rec.indicador_cog_1_2) + int(rec.indicador_cog_1_1) +
                        int(rec.indicador_cog_1_3) + int(rec.indicador_cog_2_1) +
                        int(rec.indicador_cog_2_2) +int(rec.indicador_cog_2_3) +
                        int(rec.indicador_cog_3_1) +
                        int(rec.indicador_cog_3_2) +int(rec.indicador_cog_3_3) +int(rec.indicador_cog_3_4) +
                        int(rec.indicador_cog_4_3) +int(rec.indicador_cog_4_1) + int(rec.indicador_cog_4_4) +
                        int(rec.indicador_cog_4_2) +int(rec.indicador_cog_5_2) +
                        int(rec.indicador_cog_5_3) +int(rec.indicador_cog_5_1) + int(rec.indicador_cog_5_4) + int(rec.indicador_cog_5_5) +  int(rec.indicador_cog_5_6) +  
                        int(rec.indicador_cog_6_2) +int(rec.indicador_cog_6_3) + int(rec.indicador_cog_6_1)
                    ) / 23)

                
    
            # Comunicativa (12)
                rec.prom_comunicativa = ((
                    
                int(rec.indicador_com_1_1) +
                int(rec.indicador_com_1_4) +int(rec.indicador_com_1_2) + int(rec.indicador_com_1_3) + 
                int(rec.indicador_com_2_1) + int(rec.indicador_com_2_2)+
                int(rec.indicador_com_3_1) + int(rec.indicador_com_3_2) + int(rec.indicador_com_3_3) +
                int(rec.indicador_com_4_1) + int(rec.indicador_com_4_2) + int(rec.indicador_com_4_3)

                ) / 12)
        
            # Corporal (10)
                rec.prom_corporal = ((
                int(rec.indicador_corp_1_1) + int(rec.indicador_corp_1_2) + int(rec.indicador_corp_1_3) +
                int(rec.indicador_corp_1_4) + int(rec.indicador_corp_1_5) + int(rec.indicador_corp_2_1) + int(rec.indicador_corp_2_2) +
                int(rec.indicador_corp_2_3) + int(rec.indicador_corp_2_4) + int(rec.indicador_corp_2_5)

                ) / 10)
    
            # Creativa (1)
                rec.prom_creativa = ((
                int(rec.indicador_crea_1_1) +int(rec.indicador_crea_1_2) +int(rec.indicador_crea_1_3) +
                int(rec.indicador_crea_2_1) +int(rec.indicador_crea_2_2) +int(rec.indicador_crea_2_3)
                ) / 6)

    
            # Socioafectiva (14)
                rec.prom_socioafectiva = ((
                    
                int(rec.indicador_soc_1_1) +
                int(rec.indicador_soc_1_2 ) + int(rec.indicador_soc_1_3 ) +
                int(rec.indicador_soc_1_4 ) + int(rec.indicador_soc_2_1 ) +
                int(rec.indicador_soc_2_2 ) + int(rec.indicador_soc_2_3 ) +
                int(rec.indicador_soc_2_4 ) + int(rec.indicador_soc_3_1 ) +
                int(rec.indicador_soc_3_2 ) + int(rec.indicador_soc_3_3 ) +
                int(rec.indicador_soc_3_4 ) + int(rec.indicador_soc_3_5 ) + 
                int(rec.indicador_soc_4_1 )

                ) / 14)
    
            
            # Promedio general (5 dimensiones)
                rec.prom_general = (
                    (rec.prom_cognitiva +
                    rec.prom_comunicativa +
                    rec.prom_corporal +
                    rec.prom_creativa +
                    rec.prom_socioafectiva)
                                / 5)
            
        name = fields.Char('N° del formulario')
        nino_seg_id = fields.Many2one('conectu_ninos.children', 'Niño en seguimiento',
                                    help='Informacion seguimiento del niño')
        foto = fields.Binary('Foto', help='Adjunte Fotografia', related='nino_seg_id.foto', readonly=True)
        nombre_nino = fields.Char(string='Nombre completo', readonly=True)
        edad = fields.Char(string='Edad', readonly=True, store=True)
        centro = fields.Many2one('conectu_centros.school', 'Centro', readonly=True, store=True)
        grupo = fields.Many2one('conectu_centros.grupos', 'Grupo', readonly=True, store=True)
        maestro1 = fields.Many2one('hr.employee', 'Maestro 1', readonly=True, store=True)
        maestro2 = fields.Many2one('hr.employee', 'Maestro 2', readonly=True, store=True)
        fecha_ingreso = fields.Date('Fecha de ingreso', store=True, readonly=True)
        periodo = fields.Selection(
            [('Diagnostico', 'Diagnóstico'), ('Primero', 'Primero'), ('Segundo', 'Segundo'), ('Tercero', 'Tercero')],
            'Periodo', required=True)
        fecha_seguimiento = fields.Date(string='Fecha Informe', help='Fecha de registro del seguimiento',
                                        required=True)
        mirada_integral = fields.Text(string='Mirada integral del desarrollo del niño:')

        plotly_chart = fields.Text('Chart', compute="_compute_chart")

        def _compute_chart(self):
            for rec in self:
                df = pd.DataFrame(dict(
                    r=[rec.prom_cognitiva, rec.prom_comunicativa, rec.prom_socioafectiva, rec.prom_corporal,
                    rec.prom_creativa],
                    theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                        'Corporal', 'Creativa']))
                fig = px.line_polar(df, r='r', theta='theta', line_close=True)
                fig.update_traces(fill='toself', line_color='#9FBF2C',)
                rec.plotly_chart = plotly.offline.plot(fig, include_plotlyjs=False, output_type='div')

    # Bloque 1 — Clasificación y relaciones
        
        SELEC_LOGROS = [
        ('0', 'En etapa inicial de desarrollo'),
        ('33', 'En proceso de consolidación'),
        ('66', 'Mayormente consolidado'),
        ('100', 'Consolidado'),
        ]
        indicador_cog_1_2 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (1)', default='0')
        indicador_cog_1_1 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (2)', default='0')
        indicador_cog_1_3 = fields.Selection(SELEC_LOGROS, 'Clasificación y relaciones (3)', default='0')

        indicador_cog_2_1 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (1)', default='0')
        indicador_cog_2_2 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (2)', default='0')
        indicador_cog_2_3 = fields.Selection(SELEC_LOGROS, 'Exploración, atención y memoria (3)', default='0')

        indicador_cog_3_1 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (1)', default='0')
        indicador_cog_3_2 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (2)', default='0')
        indicador_cog_3_3 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (3)', default='0')
        indicador_cog_3_4 = fields.Selection(SELEC_LOGROS, 'Orientación espacial temporal (4)', default='0')

        indicador_cog_4_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (1)', default='0')
        indicador_cog_4_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (2)', default='0')
        indicador_cog_4_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (3)', default='0')
        indicador_cog_4_4 = fields.Selection(SELEC_LOGROS, 'Pensamiento simbólico (4)', default='0')
        

        indicador_cog_5_1 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (1)', default='0')
        indicador_cog_5_2 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (2)', default='0')
        indicador_cog_5_3 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (3)', default='0')
        indicador_cog_5_4 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (4)', default='0')
        indicador_cog_5_5 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (5)', default='0')
        indicador_cog_5_6 = fields.Selection(SELEC_LOGROS, 'Razonamiento Lógico - Matemático (6)', default='0')

        indicador_cog_6_2 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (1)', default='0')
        indicador_cog_6_3 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (2)', default='0')
        indicador_cog_6_1 = fields.Selection(SELEC_LOGROS, 'Resolución de problemas (3)', default='0')

        observaciones_cognitiva = fields.Text(string='Observación Maestros:')
        prom_cognitiva = fields.Integer(string='Cognitiva', group_operator=False, store=True)

    # DIMENSION comunicativa Orientación espacial temporal
        indicador_com_1_3 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (1)', default='0')
        indicador_com_1_1 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (2)', default='0')
        indicador_com_1_2 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (3)', default='0')
        indicador_com_1_4 = fields.Selection(SELEC_LOGROS, 'Alfabetización emergente (4)', default='0')

        indicador_com_2_1 = fields.Selection(SELEC_LOGROS, 'Comunicación no verbal y multimodal (1)', default='0')
        indicador_com_2_2 = fields.Selection(SELEC_LOGROS, 'Comunicación no verbal y multimodal (2)', default='0')

        indicador_com_3_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (2)', default='0')
        indicador_com_3_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (1)', default='0')
        indicador_com_3_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje expresivo (3)', default='0')

        indicador_com_4_2 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (2)', default='0')
        indicador_com_4_1 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (1)', default='0')
        indicador_com_4_3 = fields.Selection(SELEC_LOGROS, 'Lenguaje receptivo (3)', default='0')
    
        observaciones_comunicativa = fields.Text(string='Observación Maestros:')
        prom_comunicativa = fields.Integer(string='Comunicativa', group_operator=False, store=True)

        # DIMENSION socio afecttiva
        indicador_soc_2_2 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (2)', default='0')
        indicador_soc_2_3 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (3)', default='0')
        indicador_soc_2_1 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (1)', default='0')
        indicador_soc_2_4 = fields.Selection(SELEC_LOGROS, 'Identidad y autonomía (4)', default='0')  

        indicador_soc_1_1 = fields.Selection(SELEC_LOGROS, 'Emocional (1)', default='0')
        indicador_soc_1_2 = fields.Selection(SELEC_LOGROS, 'Emocional (2)', default='0')
        indicador_soc_1_3 = fields.Selection(SELEC_LOGROS, 'Emocional (3)', default='0')
        indicador_soc_1_4 = fields.Selection(SELEC_LOGROS, 'Emocional (4)', default='0')

        indicador_soc_3_1 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (1)', default='0') 
        indicador_soc_3_4 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (4)', default='0')
        indicador_soc_3_5 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (5)', default='0')
        indicador_soc_3_3 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (3)', default='0')  
        indicador_soc_3_2 = fields.Selection(SELEC_LOGROS, 'Social-interpersonal (2)', default='0')

        indicador_soc_4_1 = fields.Selection(SELEC_LOGROS, 'Vínculos (1)', default='0')

        
        observaciones_socioafectiva = fields.Text(string='Observación Maestros:')
        prom_socioafectiva = fields.Integer(string='Socio-Afectiva', group_operator=False, store=True)

        # DIMENSION corporal
        indicador_corp_1_1 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (1)', default='0')
        indicador_corp_1_2 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (2)', default='0')
        indicador_corp_1_3 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (3)', default='0')
        indicador_corp_1_4 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (4)', default='0')
        indicador_corp_1_5 = fields.Selection(SELEC_LOGROS, 'Motricidad fina (5)', default='0')

        indicador_corp_2_1 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (1)', default='0')
        indicador_corp_2_2 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (2)', default='0')
        indicador_corp_2_3 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (3)', default='0')
        indicador_corp_2_4 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (4)', default='0')
        indicador_corp_2_5 = fields.Selection(SELEC_LOGROS, 'Motricidad gruesa (5)', default='0')
            

        observaciones_corporal = fields.Text(string='Observación Maestros:')
        prom_corporal = fields.Integer(string='Corporal', group_operator=False, store=True)

        # DIMENSION CREATIVA
        indicador_crea_1_1 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (1)', default='0')
        indicador_crea_1_2 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (2)', default='0')
        indicador_crea_1_3 = fields.Selection(SELEC_LOGROS, 'Iteración y ajuste creativo (3)', default='0')

        indicador_crea_2_1 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (1)', default='0')
        indicador_crea_2_2 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (2)', default='0')
        indicador_crea_2_3 = fields.Selection(SELEC_LOGROS, 'Pensamiento divergente (3)', default='0')
        
        observaciones_creativa = fields.Text(string='Observación Maestros:')
        prom_creativa = fields.Integer(string='Creativa', group_operator=False, store=True)

        prom_general = fields.Integer(compute="_calcula_cognitiva", string='Promedio general', group_operator=False, store=True)

        
        @api.model

        def create(self, vals):
            # Eliminar la validación que revisa el valor de 'indicador_procX'
            vals['name'] = (self.env['conectu_ninos.seg_ninos0405'].search_count(
                [('nino_seg_id', '=', vals['nino_seg_id'])])) + 1
            seg = super(seg_ninos0405, self).create(vals)
            return seg
        
        def write(self, vals):
        # Eliminar la validación que revisa el valor de 'indicador_procX'
            seg = super(seg_ninos0405, self).write(vals)
            return seg
        # fin ninos0405