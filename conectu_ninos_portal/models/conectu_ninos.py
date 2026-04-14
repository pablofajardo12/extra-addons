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
    user_id = fields.Many2one(
        'res.users', string='Usuario Portal', readonly=True, copy=False)
    user_id_fam2 = fields.Many2one(
        'res.users', string='Usuario Portal', readonly=True, copy=False)

    # Se usa para mostrar en el portal el educador que está configurado con el puesto de coordinador
    def get_coordinator(self):
        coordinador_name = ''
        Coordinador = self.env['hr.employee'].search([('company_id', '=', self.company_id.id), (
            'job_title', 'ilike', 'Coordinador'), ('active', '=', True)], limit=1)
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

    def search_partner_coincidences(self, name, identification_document, email):
        # Normalización de datos
        normalized_doc = (identification_document or '').replace('.', '').replace(',', '').replace('-', '').replace(' ', '')
        clean_email = (email or '').strip().lower()
        clean_name = (name or '').strip()

        # Buscar usuarios portal primero
        PortalUser = self.env['res.users'].sudo()
        portal_group = self.env.ref('base.group_portal')
        
        user_domain = [('groups_id', 'in', [portal_group.id])]
        partner_conditions = []
        
        # Construir condiciones para el partner
        if clean_name:
            partner_conditions.append(('name', 'ilike', clean_name))
        if normalized_doc:
            partner_conditions.append(('identification_document', '=', normalized_doc))
        if clean_email:
            partner_conditions.append(('email', '=ilike', clean_email))
        
        # Construir dominio correctamente
        if partner_conditions:
            # Crear estructura OR válida: ['|', '|', (cond1), (cond2), (cond3)]
            or_operators = ['|'] * (len(partner_conditions) - 1)
            user_domain += or_operators
            user_domain.extend([('partner_id.' + field, op, val) for field, op, val in partner_conditions])

        portal_users = PortalUser.search(user_domain)
        
        # Si encontramos usuarios portal, devolver sus partners
        if portal_users:
            return portal_users.mapped('partner_id')

        # Si no hay usuarios portal, buscar partners normales
        Partner = self.env['res.partner'].sudo()
        partner_domain = []
        
        if clean_name:
            partner_domain.append(('name', 'ilike', clean_name))
        if normalized_doc:
            partner_domain.append(('identification_document', '=', normalized_doc))
        if clean_email:
            partner_domain.append(('email', '=ilike', clean_email))
        
        if partner_domain:
            # Construir dominio OR válido
            or_operators = ['|'] * (len(partner_domain) - 1)
            partner_domain = or_operators + partner_domain
            return Partner.search(partner_domain)
        
        return Partner.browse()

    def create_portal_user(self, name, login, email, partner_id, company_id):
        self.ensure_one()  # Crear el usuario de portal
        if login is None or bool(login) == False:
            raise UserError(
                _('El usuario debe tener un correo electrónico para ser creado en el portal.'))

        user_vals = {
            'name': name,
            'login': login,
            'email': email,
            'partner_id': partner_id,
            'company_id': company_id
        }

        # Crear el usuario
        new_user = self.env['res.users'].create(user_vals)
        return new_user

    def action_sync_familiar1(self):
        self.ensure_one()
        if not self.familiar1:
            # Preparar datos para búsqueda
            idenfification_document = "{:.0f}".format(self.numdocumento_fam1).replace(
                '.', '').replace(',', '').replace('-', '').replace(' ', '')

            # Buscar coincidencias
            
            partners = self.search_partner_coincidences(
                self.nombre_fam1,
                idenfification_document,
                self.correo_fam1
            )

            if len(partners) == 1:
                # Asignar automáticamente si hay 1 coincidencia
                self.familiar1 = partners[0]
                if self.familiar1.user_id:
                    self.user_id = self.familiar1.user_id

            elif len(partners) > 1:
                # Mostrar wizard de selección si hay múltiples
                return {
                    'name': _('Seleccionar Familiar'),
                    'type': 'ir.actions.act_window',
                    'res_model': 'select.partner.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_partner_ids': partners.ids,
                        'default_original_name': self.nombre_fam1,
                        'default_original_document': idenfification_document,
                        'default_familiar_type': '1',
                        'default_child_id': self.id
                    }
                }
            else:
                # Ofrecer creación si no hay coincidencias
                return {
                    'name': _('Crear Nuevo Familiar'),
                    'type': 'ir.actions.act_window',
                    'res_model': 'create.partner.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_name': self.nombre_fam1,
                        'default_identification_document': idenfification_document,
                        'default_email': self.correo_fam1,
                        'default_familiar_type': '1',
                        'default_child_id': self.id,
                        'default_create_portal_user': True
                    }
                }
        else:
            if not self.correo_fam1 and self.familiar1.email:
                self.correo_fam1 = self.familiar1.email
            if self.familiar1.user_id:
                self.user_id = self.familiar1.user_id
            elif not self.user_id:
                user = self.create_portal_user(self.nombre_fam1, self.correo_fam1,
                                        self.correo_fam1, self.familiar1.id, self.company_id.id)
                self.user_id = user

    def action_sync_familiar2(self):
        self.ensure_one()
        if not self.familiar2:
            # Preparar datos para búsqueda
            idenfification_document = "{:.0f}".format(self.numdocumento_fam2).replace(
                '.', '').replace(',', '').replace('-', '').replace(' ', '')

            # Buscar coincidencias
            partners = self.search_partner_coincidences(
                self.nombre_fam2,
                idenfification_document,
                self.correo_fam2
            )

            if len(partners) == 1:
                # Asignar automáticamente si hay 1 coincidencia
                self.familiar2 = partners[0]
                if self.familiar2.user_id:
                    self.user_id_fam2 = self.familiar2.user_id

            elif len(partners) > 1:
                # Mostrar wizard de selección si hay múltiples
                return {
                    'name': _('Seleccionar Familiar'),
                    'type': 'ir.actions.act_window',
                    'res_model': 'select.partner.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_partner_ids': partners.ids,
                        'default_original_name': self.nombre_fam2,
                        'default_original_document': idenfification_document,
                        'default_familiar_type': '2',
                        'default_child_id': self.id
                    }
                }
            else:
                # Ofrecer creación si no hay coincidencias
                return {
                    'name': _('Crear Nuevo Familiar'),
                    'type': 'ir.actions.act_window',
                    'res_model': 'create.partner.wizard',
                    'view_mode': 'form',
                    'target': 'new',
                    'context': {
                        'default_name': self.nombre_fam2,
                        'default_identification_document': idenfification_document,
                        'default_email': self.correo_fam2,
                        'default_familiar_type': '2',
                        'default_child_id': self.id
                    }
                }
        else:
            if not self.correo_fam2:
                self.correo_fam2 = self.familiar2.email
                
            if self.familiar2.user_id:
                self.user_id_fam2 = self.familiar2.user_id
            elif not self.user_id_fam2:
                user = self.create_portal_user(self.nombre_fam2, self.correo_fam2,
                                        self.correo_fam2, self.familiar2.id, self.company_id.id)
                self.user_id_fam2 = user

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
        # 1. Definición de rangos (Incluye los modelos antiguos y los nuevos)
        model_data = {
            'conectu_ninos.seg_sonadores0': {'cognitiva': (1, 4), 'comunicativa': (5, 8), 'afectiva': (9, 14), 'corporal': (15, 25), 'creativa': (26, 27)},
            'conectu_ninos.seg_sonadores4': {'cognitiva': (1, 7), 'comunicativa': (8, 9), 'afectiva': (10, 11), 'corporal': (12, 25), 'creativa': (26, 28)},
            'conectu_ninos.seg_sonadores7': {'cognitiva': (1, 3), 'comunicativa': (4, 10), 'afectiva': (11, 16), 'corporal': (17, 28), 'creativa': (29, 30)},
            'conectu_ninos.seg_exploradores': {'cognitiva': (1, 4), 'comunicativa': (5, 11), 'afectiva': (12, 16), 'corporal': (17, 37), 'creativa': (38, 41)},
            'conectu_ninos.seg_caminadores': {'cognitiva': (1, 4), 'comunicativa': (5, 9), 'afectiva': (10, 13), 'corporal': (14, 19), 'creativa': (20, 23)},
            'conectu_ninos.seg_aventureros': {'cognitiva': (1, 9), 'comunicativa': (10, 14), 'afectiva': (15, 20), 'corporal': (21, 37), 'creativa': (38, 41)},
            'conectu_ninos.seg_investigadores': {'cognitiva': (1, 6), 'comunicativa': (7, 11), 'afectiva': (12, 15), 'corporal': (16, 27), 'creativa': (28, 30)},
            # Rangos para modelos nuevos (basados en tus archivos .py)
            'conectu_ninos.seg_ninos1224': {'cognitiva': (1, 5), 'comunicativa': (1, 5), 'afectiva': (1, 5), 'corporal': (1, 5), 'creativa': (1, 5)},
            'conectu_ninos.seg_ninos0203': {'cognitiva': (1, 5), 'comunicativa': (1, 5), 'afectiva': (1, 5), 'corporal': (1, 5), 'creativa': (1, 5)},
            'conectu_ninos.seg_ninos0304': {'cognitiva': (1, 5), 'comunicativa': (1, 5), 'afectiva': (1, 5), 'corporal': (1, 5), 'creativa': (1, 5)},
            'conectu_ninos.seg_ninos0405': {'cognitiva': (1, 6), 'comunicativa': (1, 6), 'afectiva': (1, 6), 'corporal': (1, 6), 'creativa': (1, 6)},
        }

        # 2. Mapeo de prefijos para los modelos nuevos
        prefijos = {
            'cognitiva': 'indicador_proc',
            'comunicativa': 'indicador_com',
            'afectiva': 'indicador_soc',
            'corporal': 'indicador_corp',
            'creativa': 'indicador_crea',
        }

        dimensiones = {
            'cognitiva': {'string': 'Dimensión Cognitiva', 'indicadores': []},
            'comunicativa': {'string': 'Dimensión Comunicativa', 'indicadores': []},
            'afectiva': {'string': 'Socio-Afectiva', 'indicadores': []},
            'corporal': {'string': 'Dimensión Corporal', 'indicadores': []},
            'creativa': {'string': 'Dimensión Creativa', 'indicadores': []},
        }

        if not res_model or not res_id or res_model not in model_data:
            return dimensiones

        record = self.env[res_model].browse(res_id)
        ranges = model_data[res_model]

        for dim, (start, end) in ranges.items():
            for i in range(start, end + 1):
                # Determinamos el nombre técnico del campo
                if 'seg_ninos' in res_model:
                    if res_model == 'conectu_ninos.seg_ninos0405':
                        # Lógica especial para 4-5 años (formato proc_1_1)
                        sub = 1 if i <= 3 else 2
                        idx = i if i <= 3 else i - 3
                        field_name = f"{prefijos[dim]}_{sub}_{idx}"
                    else:
                        # Formato estándar para modelos nuevos (com1, com2...)
                        field_name = f"{prefijos[dim]}{i}"
                else:
                    # Formato para modelos antiguos (siempre proc)
                    field_name = f"indicador_proc{i}"

                # Extraemos la información si el campo existe
                if field_name in record._fields:
                    val = getattr(record, field_name)
                    # Obtenemos el texto de la selección (ej: 'LOGRA')
                    label = dict(record._fields[field_name].selection).get(val, val)
                    
                    dimensiones[dim]['indicadores'].append({
                        'indicador': record._fields[field_name].string,
                        'valor': label,
                        'num': i,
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
                'conectu_ninos.seg_ninos1224',
                'conectu_ninos.seg_ninos0203',
                'conectu_ninos.seg_ninos0304',
                'conectu_ninos.seg_ninos0405',
            ]   

            grupos = {
                'Soñadores 0-3': 'conectu_ninos.seg_sonadores0',
                'Soñadores 4-6': 'conectu_ninos.seg_sonadores4',
                'Soñadores 7-12': 'conectu_ninos.seg_sonadores7',
                'Exploradores': 'conectu_ninos.seg_exploradores',
                'Caminadores': 'conectu_ninos.seg_caminadores',
                'Aventureros': 'conectu_ninos.seg_aventureros',
                'Investigadores': 'conectu_ninos.seg_investigadores',
                '12 a 24 meses': 'conectu_ninos.seg_ninos1224',
                '02 a 03 años': 'conectu_ninos.seg_ninos0203',
                '03 a 04 años': 'conectu_ninos.seg_ninos0304',
                '04 a 05 años': 'conectu_ninos.seg_ninos0405',
            }

            # Solo traer los informes del grupo actual del niño
            # Obtenemos el valor técnico del campo selection
            grupo = child.formato_nivel
            informe_modelo = grupos.get(grupo)

            # Verificamos que el modelo exista en el mapa antes de buscar en la BD
            # Esto evita el KeyError: False si el campo está vacío o no coincide
            if informe_modelo:
                informes = self.env[informe_modelo].search(
                    [('nino_seg_id', '=', child.id)])
                for informe in informes:
                    informes_obj.append(informe)
            else:
                # Opcional: podrías registrar un log si el nivel no está mapeado
                continue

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
        asistencias = self.env['asistencia.diaria'].search(
            [('nino_id', '=', self.id)])
        result = []
        for asistencia in asistencias:
            result.append({
                'title': 'Asistencia' if asistencia.presente else 'No Asistió',
                'start': asistencia.date,
                'backgroundColor': '#cr180a' if asistencia.presente else '#C6C6C6',
                'borderColor': '#cr180a' if asistencia.presente else '#C6C6C6',
            })
        return result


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
        result = self.env.ref(
            'conectu_ninos.action_form_card2')._render_qweb_html([self.id])
        html = result[0]  # Acceder al HTML
        return html


class ConectuNinosAlertas(models.Model):
    _inherit = 'conectu_ninos.alertas'

    def _get_as_html(self):
        self.ensure_one()
        report_action = self.env.ref(
            'conectu_ninos.action_form_card1')._render_qweb_html([self.id])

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



##

class seg_ninos1224(models.Model):
    _inherit = 'conectu_ninos.seg_ninos1224'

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
        return self.env.ref('conectu_ninos.action_form_ninos1224')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_ninos1224').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')



class seg_ninos0203(models.Model):
    _inherit = 'conectu_ninos.seg_ninos0203'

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
        return self.env.ref('conectu_ninos.action_form_ninos0203')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_ninos0203').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')


class seg_ninos0304(models.Model):
    _inherit = 'conectu_ninos.seg_ninos0304'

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
        return self.env.ref('conectu_ninos.action_form_ninos0304')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_ninos0304').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')



class seg_ninos0405(models.Model):
    _inherit = 'conectu_ninos.seg_ninos0405'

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
        return self.env.ref('conectu_ninos.action_form_ninos0405')

    def _get_report_action(self):
        return self.env.ref('conectu_ninos.action_form_ninos0405').report_action(self)

    def get_report_url(self):
        return self._get_report_action().get('url')