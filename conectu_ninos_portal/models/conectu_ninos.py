# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _


class ConectuNinos(models.Model):
    _name = 'conectu_ninos.children'
    _inherit = ['conectu_ninos.children', 'portal.mixin',
                'mail.thread', 'mail.activity.mixin']

    # Familiar 1
    familiar1 = fields.Many2one('res.partner', string='Familiar 1')

    # Familiar 2
    familiar2 = fields.Many2one('res.partner', string='Familiar 2')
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
