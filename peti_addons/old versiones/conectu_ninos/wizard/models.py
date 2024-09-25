# -*- coding: utf-8 -*-

from odoo import _, api, fields, models

import datetime


class CambioGrupo(models.TransientModel):
    _name = 'cambio.grupo'
    _description = 'Modelo transitorio para el cambio de grupo masivo'

    school_id = fields.Many2one('conectu_centros.school', 'Nuevo centro', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Nuevo grupo', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one('hr.employee', 'Nuevo maestro', required=True, help='maestro Principal')
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nuevo Nivel de informe',
        required=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'Familiar')],
                                 string='Nueva modalidad')

    @api.model
    def create(self, values):
        wizard = super(CambioGrupo, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Matriculado':
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'formato_nivel': children.formato_nivel,
                     'estado': 'Cambio',
                     'school_id_new': wizard.school_id.id, 'grupo_id_new': wizard.grupo_id.id,
                     'maestro1_new': wizard.maestro1.id, 'formato_nivel_new': wizard.formato_nivel,
                     'modalidad': wizard.modalidad, 'fecha': datetime.date.today()})

        return wizard


class RetirarVarios(models.TransientModel):
    _name = 'retirar.varios'
    _description = 'Modelo transitorio para retirar niños masivamente'

    fecha = fields.Date('Fecha de retiro', required=True)
    motivo_retiro = fields.Selection([('Grado', 'Grado'), ('Cambio de domicilio', 'Cambio de domicilio'),
                                      ('Traslado de institucion', 'Traslado de sustitución'),
                                      ('Inasistencia recurrente', 'Inasistencia recurrente'),
                                      ('Retiro voluntario', 'Retiro voluntario'), ('Alto costo', 'Alto costo'),
                                      ('Enfermedad', 'Enfermedad'),
                                      ('Cambio de modalidad', 'Cambio de modalidad'), ('Otro', 'Otro')],
                                     'Motivo del retiro', required=True)
    seguimiento = fields.Selection(
        [('Informes', 'Informes'), ('Avances', 'Avances'), ('Alertas', 'Alertas'), ('Documentacion', 'Documentación'),
         ('Otro', 'Otro')])

    @api.model
    def create(self, values):
        wizard = super(RetirarVarios, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Matriculado':
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'formato_nivel': children.formato_nivel,
                     'edad_retiro': children.calcularEdad(), 'estado': 'Retiro',
                     'motivo_retiro': wizard.motivo_retiro, 'seguimiento': wizard.seguimiento, 'fecha': wizard.fecha})

        return wizard


class ReingresarVarios(models.TransientModel):
    _name = 'reingresar.varios'
    _description = 'Modelo transitorio para reingresar niños masivamente'

    school_id = fields.Many2one('conectu_centros.school', 'Nuevo centro', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Nuevo grupo', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one('hr.employee', 'Nuevo maestro', required=True, help='maestro Principal')
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nuevo Nivel de informe',
        required=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'Familiar')],
                                 string='Nueva modalidad')

    @api.model
    def create(self, values):
        wizard = super(ReingresarVarios, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Retirado':
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'formato_nivel': children.formato_nivel,
                     'estado': 'Reingreso',
                     'school_id_new': wizard.school_id.id, 'grupo_id_new': wizard.grupo_id.id,
                     'maestro1_new': wizard.maestro1.id, 'formato_nivel_new': wizard.formato_nivel,
                     'modalidad': wizard.modalidad, 'fecha': datetime.date.today()})

        return wizard


class CerrarAlerta(models.TransientModel):
    _name = 'cerrar.alerta'
    _description = 'Modelo transitorio para cerrar la alerta'

    alerta_id = fields.Integer('id de la alerta')
    n_seguimientos = fields.Integer('N° de seguimientos realizados')
    n_inasistencia = fields.Integer('N° de inasistencias')
    n_sesiones = fields.Integer('N° de sesiones realizadas')
    resumen = fields.Text('Resumen del proceso')
    evaluacion = fields.Text('Evaluación de los resultados')
    motivo = fields.Text('Motivo del cierre')
    fecha_cierre = fields.Date('Fecha del cierre')

    @api.model
    def create(self, values):
        cerrar = super(CerrarAlerta, self).create(values)
        self.env['conectu_ninos.alertas'].search([('id', '=', cerrar.alerta_id)]).write(
            {'n_seguimientos': cerrar.n_seguimientos, 'n_inasistencia': cerrar.n_inasistencia,
             'n_sesiones': cerrar.n_sesiones, 'resumen': cerrar.resumen, 'evaluacion': cerrar.evaluacion,
             'motivo': cerrar.motivo, 'fecha_cierre': cerrar.fecha_cierre, 'estado_alerta': 'Cerrado'})
        return cerrar
