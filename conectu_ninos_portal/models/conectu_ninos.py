# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from markupsafe import Markup
import plotly.graph_objs as go
import plotly.offline
import pandas as pd

layout = go.Layout(
    xaxis=dict(title='Indicadores'),
    yaxis=dict(title='Valor'),
    margin=dict(l=40, r=40, t=40, b=40),
    showlegend=False,
    width=500,
    height=400,
)


class ConectuNinos(models.Model):
    _name = 'conectu_ninos.children'
    _inherit = ['conectu_ninos.children', 'portal.mixin',
                'mail.thread', 'mail.activity.mixin']

    # Familiar 1
    familiar1 = fields.Many2one('res.partner', string='Familiar 1')

    # Familiar 2
    familiar2 = fields.Many2one('res.partner', string='Familiar 2')

    # Se usará un solo usuario portal para el niño
    user_id = fields.Many2one('res.users', string='Usuario Portal', readonly=True, copy=False)
    
    #Se usa para mostrar en el portal el educador que está configurado con el puesto de coordinador
    def get_coordinator(self):
        coordinador_name = ''
        Coordinador = self.env['hr.employee'].search([('company_id','=',self.company_id.id),('job_title','ilike','Coordinador'),('active','=',True)],limit = 1)
        if Coordinador:
            coordinador_name = Coordinador.name
        return coordinador_name

    def _get_identification_types(self):
        identification_types = {
            'Cédula de Ciudadania':  '13',
            'Cédula Extranjeria': '22',
            'tarjeta de identidad': '12',
            'Identificación Extranjera': '42',
            'Pasaporte': '41',
        }
        return identification_types

    def action_sync_familiar1(self):
        if self.familiar1:
            if not self.familiar1.name:
                self.familiar1.name = self.nombre_fam1

            identification_type = self._get_identification_types().get(
                self.tdocumento_fam1, False)
            document_type = False
            if identification_type:
                document_type = self.env['res.partner.document.type'].search(
                    [('code', '=', identification_type)], limit=1)

            idenfification_document = "{:.0f}".format(self.numdocumento_fam1).replace(
                '.', '').replace(',', '').replace('-', '').replace(' ', '')

            if not self.familiar1.document_type_id:
                self.familiar1.document_type_id = document_type
            if not self.familiar1.identification_document:
                self.familiar1.identification_document = idenfification_document

            notification = {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Alerta'),
                    'type': 'success',
                    'message': _('Familiar 1 ha sido sincronizado'),
                    'sticky': False,
                }
            }
            return notification

    def action_sync_familiar2(self):
        if self.familiar2:
            if not self.familiar2.name:
                self.familiar2.name = self.nombre_fam2

            identification_type = self._get_identification_types().get(
                self.tdocumento_fam2, False)
            document_type = False
            if identification_type:
                document_type = self.env['res.partner.document.type'].search(
                    [('code', '=', identification_type)], limit=1)

            idenfification_document = "{:.0f}".format(self.numdocumento_fam2).replace(
                '.', '').replace(',', '').replace('-', '').replace(' ', '')

            # convertir a entero evitando errores de tipo de datos
            try:
                idenfification_document = idenfification_document
            except ValueError:
                idenfification_document = False

            if not self.familiar2.document_type_id:
                self.familiar2.document_type_id = document_type
            if not self.familiar2.identification_document:
                self.familiar2.identification_document = idenfification_document

            notification = {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Alert'),
                    'type': 'success',
                    'message': _('Familiar 2 ha sido sincronizado'),
                    'sticky': False,
                }
            }
            return notification

    def _get_familiar_data(self):
        family = []
        family.append({
            'nombre': self.nombre_fam1,
            'parentesco': self.parentesco_fam1,
            # ... other fields for familiar 1
        })
        family.append({
            'nombre': self.nombre_fam2,
            'parentesco': self.parentesco_fam2,
            # ... other fields for familiar 2
        })
        return family

    def _compute_access_url(self):
        super(ConectuNinos, self)._compute_access_url()
        for child in self:
            child.access_url = '/my/children/%s' % (child.id)

    def get_portal_url(self, suffix=None, report_type=None, download=None, query_string=None, anchor=None):
        """
            Get a portal url for this model, including access_token.
            The associated route must handle the flags for them to have any effect.
            - suffix: string to append to the url, before the query string
            - report_type: report_type query string, often one of: html, pdf, text
            - download: set the download query string to true
            - query_string: additional query string
            - anchor: string to append after the anchor #
        """
        self.ensure_one()
        url = self.access_url + '%s?access_token=%s%s%s%s%s' % (
            suffix if suffix else '',
            self._portal_ensure_token(),
            '&report_type=%s' % report_type if report_type else '',
            '&download=true' if download else '',
            query_string if query_string else '',
            '#%s' % anchor if anchor else ''
        )
        return url

    def action_view_portal(self):
        self.ensure_one()

        return {
            'type': 'ir.actions.act_url',
            'url': self.get_portal_url(),
            'target': 'self',
        }

    def get_diagnostico_nino(self, res_model=None, res_id=None):

        model_data = {
            'conectu_ninos.seg_sonadores0': {'cognitiva': (1, 4), 'comunicativa': (5, 8), 'afectiva': (9, 14), 'corporal': (15, 25), 'creativa': (26, 27)},
            'conectu_ninos.seg_sonadores4': {'cognitiva': (1, 7), 'comunicativa': (8, 9), 'afectiva': (10, 11), 'corporal': (12, 25), 'creativa': (26, 28)},
            'conectu_ninos.seg_sonadores7': {'cognitiva': (1, 3), 'comunicativa': (4, 10), 'afectiva': (11, 16), 'corporal': (17, 28), 'creativa': (29, 30)},
            'conectu_ninos.seg_exploradores': {'cognitiva': (1, 4), 'comunicativa': (5, 11), 'afectiva': (12, 16), 'corporal': (17, 37), 'creativa': (38, 41)},
            'conectu_ninos.seg_caminadores': {'cognitiva': (1, 4), 'comunicativa': (5, 9), 'afectiva': (10, 13), 'corporal': (14, 19), 'creativa': (20, 23)},
            'conectu_ninos.seg_aventureros': {'cognitiva': (1, 9), 'comunicativa': (10, 14), 'afectiva': (15, 20), 'corporal': (21, 37), 'creativa': (38, 41)},
            'conectu_ninos.seg_investigadores': {'cognitiva': (1, 6), 'comunicativa': (7, 11), 'afectiva': (12, 15), 'corporal': (16, 27), 'creativa': (28, 30)},
        }

        dimensiones = {
            'cognitiva': {'string': 'Dimensión Cognitiva', 'indicadores': []},
            'comunicativa': {'string': 'Dimensión Comunicativa', 'indicadores': []},
            'afectiva': {'string': 'Socio-Afectiva', 'indicadores': []},
            'corporal': {'string': 'Dimensión Corporal', 'indicadores': []},
            'creativa': {'string': 'Dimensión Creativa', 'indicadores': []},
        }

        if not res_model or not res_id:
            return dimensiones

        diagnostico = self.env[res_model].browse(res_id)
        ranges = model_data.get(res_model)

        for field in diagnostico._fields:
            if 'indicador_proc' in field:
                try:  # Manejar posibles errores de conversión
                    num = int(field.split('indicador_proc')[-1])
                except ValueError:
                    continue  # si no es el formato correcto se salta el campo

                string = diagnostico.fields_get(allfields=[field])[
                    field]['string']

                if diagnostico._fields[field].type == 'selection':
                    valor = dict(diagnostico._fields[field].selection).get(
                        diagnostico[field])
                else:
                    valor = diagnostico[field]
                if valor:
                    for dimension, rango in ranges.items():
                        if rango and rango[0] <= num <= rango[1]:
                            dimensiones[dimension]['indicadores'].append({
                                'indicador': string,
                                'valor': valor,
                                'num': num,
                                'modelo': res_model
                            })

        return dimensiones

    def get_informes(self):
        informes_obj = []
        for child in self:
            modelos_informes = [
                'conectu_ninos.seg_sonadores0',
                'conectu_ninos.seg_sonadores4',
                'conectu_ninos.seg_sonadores7',
                'conectu_ninos.seg_exploradores',
                'conectu_ninos.seg_caminadores',
                'conectu_ninos.seg_aventureros',
                'conectu_ninos.seg_investigadores',
            ]

            grupos = {
                'Soñadores 0-3': 'conectu_ninos.seg_sonadores0',
                'Soñadores 4-6': 'conectu_ninos.seg_sonadores4',
                'Soñadores 7-12': 'conectu_ninos.seg_sonadores7',
                'Exploradores': 'conectu_ninos.seg_exploradores',
                'Caminadores': 'conectu_ninos.seg_caminadores',
                'Aventureros': 'conectu_ninos.seg_aventureros',
                'Investigadores': 'conectu_ninos.seg_investigadores',
            }

            # Solo traer los informes del grupo actual del niño
            grupo = child.formato_nivel
            informe_modelo = grupos.get(grupo, False)
            informes = self.env[informe_modelo].search(
                [('nino_seg_id', '=', child.id)])
            for informe in informes:
                informes_obj.append(informe)

        return informes_obj

    def _get_alertas(self):
        self.ensure_one()
        alertas = self.env['conectu_ninos.alertas'].search(
            [('nino_alerta_id', '=', self.id)])
            
        return alertas
    
    def _get_avances(self):
        self.ensure_one()
        avances = self.env['conectu_ninos.avances'].search(
                [('nino_avan_id', '=', self.id)])
        return avances

    def get_asistencias(self):
        asistencias = self.env['asistencia.diaria'].search([('nino_id', '=', self.id)])
        result = []
        for asistencia in asistencias:
            result.append({
                'title': 'Asistencia' if asistencia.presente else 'No Asistió', 
                'start': asistencia.date,
                'backgroundColor': '#cr180a' if asistencia.presente else '#C6C6C6',
                'borderColor': '#cr180a' if asistencia.presente else '#C6C6C6',
            })
        return result

    def action_create_portal_user(self):
        self.ensure_one()
        if self.user_id:
            raise UserError(_("Este niño ya tiene un usuario de portal asignado."))
        if not self.familiar1 and not self.familiar2:
            raise UserError(_("El niño debe tener al menos un familiar asignado para crear un usuario de portal."))
            
        # Crear el usuario de portal
        user_vals = {
            'name': "Familiar de %s" % self.nombre,
            'login': self.correo_fam1 or self.correo_fam2 or f'nino_{self.id}',
            'email': self.correo_fam1 or self.correo_fam2,
            'partner_id': self.familiar1.id if self.familiar1 else False,
            'company_id': self.company_id.id if self.company_id else False,
            'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])],
        }

        # Crear el usuario
        new_user = self.env['res.users'].create(user_vals)

        # Asignar el usuario al niño
        self.user_id = new_user.id

        # Generar un token de acceso si utilizas portal.mixin
        self._compute_access_url()

        # Opcional: Enviar una notificación o correo electrónico
        notification = {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Éxito'),
                'type': 'success',
                'message': _('Usuario de portal creado exitosamente.'),
                'sticky': False,
            }
        }
        return notification
        
class ConectuNinosAlertas(models.Model):
    _inherit = 'conectu_ninos.alertas'

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_card1')

class ConectuNinosAvances(models.Model):
    _inherit = 'conectu_ninos.avances'

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_card2')

class ConectuNinosAvances(models.Model):
    _inherit = 'conectu_ninos.avances'

    def _get_as_html(self):
        self.ensure_one()
        result = self.env.ref('conectu_ninos.action_form_card2')._render_qweb_html([self.id])
        html = result[0] # Acceder al HTML
        return html

class ConectuNinosAlertas(models.Model):
    _inherit = 'conectu_ninos.alertas'

    def _get_as_html(self):
        self.ensure_one()
        report_action = self.env.ref('conectu_ninos.action_form_card1')._render_qweb_html([self.id])

        return Markup(report_action)

class segSonadores0(models.Model):
    _inherit = 'conectu_ninos.seg_sonadores0'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False,
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_sonadores0')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_sonadores0').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')


class segSonadores4(models.Model):
    _inherit = 'conectu_ninos.seg_sonadores4'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself',
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_sonadores4')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_sonadores4').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')

class segSonadores7(models.Model):
    _inherit = 'conectu_ninos.seg_sonadores7'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_sonadores7')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_sonadores7').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')

class segAventureros(models.Model):
    _inherit = 'conectu_ninos.seg_aventureros'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html
    
    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_aventureros')
    
    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_aventureros').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')

class segExploradores(models.Model):
    _inherit = 'conectu_ninos.seg_exploradores'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_exploradores')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_exploradores').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')


class segCaminadores(models.Model):
    _inherit = 'conectu_ninos.seg_caminadores'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html

    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_caminadores')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_caminadores').report_action(self)

    def get_report_url(self):
        print(self._get_report_action())
        return self._get_report_action().get('url')


class segInvestigadores(models.Model):
    _inherit = 'conectu_ninos.seg_investigadores'

    plotly_chart_html = fields.Html(
        compute='_compute_plotly_chart_html', string='Plotly Chart HTML',
        sanitize=False,
        sanitize_tags=False,
        sanitize_attributes=False
    )

    def _compute_plotly_chart_html(self):
        for record in self:
            df = pd.DataFrame(dict(
                r=[
                    record.prom_cognitiva, record.prom_comunicativa, record.prom_socioafectiva, record.prom_corporal,
                    record.prom_creativa
                ],
                theta=['Cognitiva', 'Comunicativa', 'Socio-afectiva',
                       'Corporal', 'Creativa']))
            # Generar el HTML del gráfico
            plot_html = plotly.offline.plot({
                'data': [go.Scatterpolar(
                    r=df['r'],
                    theta=df['theta'],
                    fill='toself'
                )],
                'layout': layout
            }, output_type='div', include_plotlyjs='cdn')

            record.plotly_chart_html = plot_html
    
    def _get_report_name(self):
        return self.env.ref('conectu_ninos.action_form_investigadores')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_investigadores').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')

