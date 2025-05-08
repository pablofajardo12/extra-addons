# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

from odoo import models, fields, api, _

class ConectuNinosMassMail(models.TransientModel):
    _name = 'conectu.ninos.mass.mail'
    _description = 'Conectu Ninos Mass Mail'

    subject = fields.Char('Subject', required=True)
    body = fields.Html('Body', required=True)

    def send_mail(self):
        children = self.env['conectu.ninos.children'].search([])
        for child in children:
            child.message_post(
                subject=self.subject,
                body=self.body,
                subtype_id=self.env.ref('mail.mt_comment').id
            )
        return True