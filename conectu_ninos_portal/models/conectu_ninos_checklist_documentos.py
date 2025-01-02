# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _


class LineasDocumentos(models.Model):
    _inherit = "lineas.documentos"
    
    attachment_id = fields.Many2one('ir.attachment', string="Adjunto")
    attachment_datas = fields.Binary('Documento', related='attachment_id.datas')

    @api.model_create_multi
    def create(self, vals_list):
        res = super(LineasDocumentos, self).create(vals_list)
        for vals, record in zip(vals_list, res.with_context(clean_context=True)):
            self.create_attachment(vals=vals, record=record)
        return res

    def write(self, vals):
        res = super(LineasDocumentos, self).write(vals)
        self.create_attachment(vals=vals, record=self)
        return res


    def create_attachment(self, vals, record):
        # Si se pasa 'attachment_datas' vacío o False, eliminamos el archivo adjunto
        if vals.get('attachment_datas') is False or vals.get('attachment_datas') == '':
            if record.attachment_id:  
                record.attachment_id.unlink()  
                record.attachment_id = False  
            return
        
        if vals.get('attachment_datas'):
            if record.attachment_id:  # Si ya existe un adjunto, actualiza el adjunto existente
                attachment = record.attachment_id
                attachment_vals = {
                    'name': str(self.niño_id.id) + '_' + str(self.documento_id.name),
                    'datas': vals.get('attachment_datas'),
                }

                attachment.write(attachment_vals)
            else:
                attachment_vals = {
                    'name': str(self.niño_id.id) + '_' + str(self.documento_id.name),
                    'datas': vals.get('attachment_datas'),
                    'res_model': 'lineas.documentos',
                    'res_id': record.id,
                }
                attachment = self.env['ir.attachment'].sudo().create(attachment_vals)
                record.attachment_id = attachment.id

    