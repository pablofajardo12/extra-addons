# -*- coding: utf-8 -*-

from odoo import _, api, fields, models

import datetime


class CambioGrupo(models.TransientModel):
    _name = 'cambio.grupo'
    _description = 'Modelo transitorio para el cambio de grupo masivo'

    school_id = fields.Many2one('conectu_centros.school', 'Nuevo centro', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Nuevo grupo', required=True,
                               help='School of the following standard', domain="[('centro_gru_id', '=', school_id)]")
    periodo = fields.Many2one('conectu_centros.periodos', related="grupo_id.periodo_id", string='Nuevo Período', store=True, readonly=True)
    maestro1 = fields.Many2one('hr.employee', 'Nuevo maestro', related="grupo_id.maestro", help='maestro Principal', store=True, readonly=True)
    maestro2 = fields.Many2one('hr.employee', 'Nuevo maestro 2', related="grupo_id.maestro2", help='maestro 2', store=True, readonly=True)
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Informe periódico (0-3 meses)'), ('Soñadores 4-6', 'Informe periódico (4-6 meses)'),
         ('Soñadores 7-12', 'Informe periódico (7-12 meses)'), ('Caminadores', 'Informe periódico 1 a 2 años'), ('Exploradores', 'Informe periódico 2 a 3 años'),
         ('Aventureros', 'Informe periódico 3 a 4 años'), ('Investigadores', 'Informe periódico 4 a 5 años '), 
         ('12-24 Meses', 'Informe periódico 12 a 24 meses'),('02-03 Anios', 'Informe periódico 2 años a 2 años y 11 meses'),('03-04 Anios', 'Informe periódico 3 años a 3 años y 11 meses'),('04-05 Anios', 'Informe periódico 4 años a 5 años')], string='Tipo de Informe', required=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')],
                                 string='Nueva modalidad', readonly=True, store=True, related="grupo_id.modalidad")

    @api.model
    def create(self, values):
        wizard = super(CambioGrupo, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Matriculado':
                #crea el historial para el niño para el cambio de grupo
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'maestro2': children.maestro2.id,
                     'formato_nivel': children.formato_nivel, 'periodo': children.periodo.id,
                     'modalidad': children.modalidad, 'estado_anterior': 'Matriculado',
                     'estado_new': 'Cambio',
                     'school_id_new': wizard.school_id.id, 'grupo_id_new': wizard.grupo_id.id,
                     'periodo_new': wizard.periodo.id,
                     'maestro1_new': wizard.maestro1.id, 'maestro2_new': wizard.maestro2.id,
                     'formato_nivel_new': wizard.formato_nivel,
                     'modalidad_new': wizard.modalidad, 'fecha': datetime.date.today()})
                children.school_id = wizard.school_id
                children.grupo_id = wizard.grupo_id

        return wizard

    @api.onchange('school_id')
    def _onchange_school_id(self):
        company_id = self.school_id.company_id.id
        domain = "[('company_id', '=', " + str(company_id) + ")]"
        return {'domain': {'maestro1': domain}}

    # @api.onchange('grupo_id')
    # def _onchage_grupo(self):
    #     self.modalidad = self.grupo_id.modalidad
    #     self.periodo = self.grupo_id.periodo_id
    #     self.maestro1 = self.grupo_id.maestro
    #     self.maestro2 = self.grupo_id.maestro2


class RetirarVarios(models.TransientModel):
    _name = 'retirar.varios'
    _description = 'Modelo transitorio para retirar niños masivamente'

    fecha = fields.Date('Fecha de retiro', required=True)
    motivo_retiro = fields.Selection([('Grado', 'Grado'), ('Cambio de domicilio', 'Cambio de domicilio'),
                                      ('Traslado de institución', 'Traslado de institución'),
                                      ('Inasistencia recurrente', 'Inasistencia recurrente'),
                                      ('Retiro voluntario', 'Retiro voluntario'),
                                      ('Alto costo', 'Alto costo'), ('Enfermedad', 'Enfermedad'),
                                      ('Cambio de modalidad', 'Cambio de modalidad')], 'Motivo de retiro')
    cambio_estatus = fields.Many2one('cambio.estatus', 'Cambio estatus')

    @api.model
    def create(self, values):
        wizard = super(RetirarVarios, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Matriculado':
                fecha_actual = fields.Date.today()
                edad_retiro = children.calcularEdad(fecha_actual)
                # crea el historial para el retiro de varios niños
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'maestro2': children.maestro2.id,
                     'motivo_retiro': wizard.motivo_retiro, 'formato_nivel': children.formato_nivel,
                     'periodo': children.periodo.id, 'edad_retiro': edad_retiro,
                     'modalidad': children.modalidad, 'estado_anterior': 'Matriculado',
                     'estado_new': 'Retiro', 'fecha': wizard.fecha})
                children.estado = 'Retirado'

        return wizard


class ReingresarVarios(models.TransientModel):
    _name = 'reingresar.varios'
    _description = 'Modelo transitorio para reingresar niños masivamente'

    school_id = fields.Many2one('conectu_centros.school', 'Nuevo centro', required=True,
                               help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Nuevo grupo', required=True,
                               help='School of the following standard', domain="[('centro_gru_id', '=', school_id)]")
    periodo = fields.Many2one('conectu_centros.periodos', related="grupo_id.periodo_id", string='Nuevo Período',
                              store=True, readonly=True)
    maestro1 = fields.Many2one('hr.employee', 'Nuevo maestro', related="grupo_id.maestro", help='maestro Principal',
                               store=True, readonly=True)
    maestro2 = fields.Many2one('hr.employee', 'Nuevo maestro 2', related="grupo_id.maestro2", help='maestro 2',
                               store=True, readonly=True)
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nuevo Tipo de informe',
        required=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')],
                                 string='Nueva modalidad', readonly=True, store=True, related="grupo_id.modalidad")

    @api.model
    def create(self, values):
        wizard = super(ReingresarVarios, self).create(values)
        for i in self.env.context.get('active_ids'):
            children = self.env["conectu_ninos.children"].search([('id', '=', i)])
            if children.estado == 'Retirado':
                # crea el historial para el niño para el reingreso
                self.env['conectu_ninos.historial'].create(
                    {'id_niño': children.id, 'school_id': children.school_id.id, 'grupo_id': children.grupo_id.id,
                     'maestro1': children.maestro1.id, 'maestro2': children.maestro2.id,
                     'formato_nivel': children.formato_nivel, 'periodo': children.periodo.id,
                     'modalidad': children.modalidad, 'estado_anterior': 'Matriculado',
                     'estado_new': 'Reingreso',
                     'school_id_new': wizard.school_id.id, 'grupo_id_new': wizard.grupo_id.id,
                     'periodo_new': wizard.periodo.id,
                     'maestro1_new': wizard.maestro1.id, 'maestro2_new': wizard.maestro2.id,
                     'formato_nivel_new': wizard.formato_nivel,
                     'modalidad_new': wizard.modalidad, 'fecha': datetime.date.today()})
                children.school_id = wizard.school_id
                children.grupo_id = wizard.grupo_id
                children.estado = 'Matriculado'

        return wizard

    @api.onchange('school_id')
    def _onchange_school_id(self):
        company_id = self.school_id.company_id.id
        domain = "[('company_id', '=', " + str(company_id) + ")]"
        return {'domain': {'maestro1': domain}}


class CerrarAlerta(models.TransientModel):
    _name = 'cerrar.alerta'
    _description = 'Modelo transitorio para cerrar la alerta'

    alerta_id = fields.Integer('id de la alerta')
    n_seguimientos = fields.Integer('N° de seguimientos realizados')
    n_inasistencia = fields.Integer('N° de inasistencias', readonly=True)
    n_sesiones = fields.Integer('N° de sesiones realizadas')
    resumen = fields.Text('Resumen del proceso')
    evaluacion = fields.Text('Evaluación de los resultados')
    motivo = fields.Text('Motivo del cierre')
    fecha_cierre = fields.Date('Fecha del cierre')
    quien_asistio = fields.Char('Nombre de la persona que asiste al cierre')
    parentesco_asistente = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'), ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'),
         ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco Asistente', help='Seleccione parentesco')

    @api.model
    def create(self, values):
        cerrar = super(CerrarAlerta, self).create(values)
        self.env['conectu_ninos.alertas'].search([('id', '=', cerrar.alerta_id)]).write(
            {'n_seguimientos': cerrar.n_seguimientos, 'n_inasistencia': cerrar.n_inasistencia,
             'n_sesiones': cerrar.n_sesiones, 'resumen': cerrar.resumen, 'evaluacion': cerrar.evaluacion,
             'motivo': cerrar.motivo, 'fecha_cierre': cerrar.fecha_cierre, 'estado_alerta': 'Cerrado',
             'quien_asistio': cerrar.quien_asistio, 'parentesco_asistente': cerrar.parentesco_asistente})
        return cerrar
