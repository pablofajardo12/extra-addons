# -*- coding: utf-8 -*-
import math

import calendar
import datetime
from email.policy import default
from optparse import Values
import re
import base64
from tracemalloc import DomainFilter

from dateutil.relativedelta import relativedelta
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
from odoo.tools.translate import _

# from lxml import etree
# added import statement in try-except because when server runs on
# windows operating system issue arise because this library is not in Windows.
try:
    from odoo.tools import image_colorize
except:
    image_colorize = False


class children(models.Model):
    _name = 'conectu_ninos.children'
    _description = 'Informacion del Niño'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nombre'

    # _order = "is_off_balance, code, company_id"
    # _check_company_auto = True

    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('hr', 'static/src/img',
                                         'default_image.png')
        return base64.b64encode(open(image_path, 'rb').read())


    foto = fields.Binary('Foto', default=_default_image, help='Adjunte Fotografia')
    nombre = fields.Char(string='Nombre', required=True)
    apellido = fields.Char(string='Apellidos', required=True)
    madre_gestante = fields.Boolean('¿Es madre gestante?', help='Habilita los campos para madre gestante')
    control_prenatal = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Ha iniciado Control Prenatal?')
    convivencia_madre = fields.Char(string='Con quien vive la Madre Gestante')
    apoyo_familiar = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Cuenta con el Apoyo de un Familiar?')
    compania_embarazo = fields.Char(string='¿Quién esta acompañando el proceso de embarazo?')
    religion = fields.Char(string='¿Qué creencia religiosa ó valores éticos/morales comparte la familia?')
    escolaridad = fields.Selection([('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
                                    ('Tecnologico', 'Tecnologico'), ('Profesional', 'Profesional'),
                                    ('Postgrado', 'Postgrado')], 'Nivel Estudio',
                                   help='Seleccione grado de escolaridad')

    programa_gestante = fields.Selection([('No', 'No'), ('Si', 'Si')], string='¿Viene programa Madre Gestante?')
    nacimiento_fecha = fields.Date(string='Fecha de Nacimiento', required=True)
    nacionalidad = fields.Char(string='Nacionalidad')
    country_id = fields.Char(string='Pais Nacimiento')
    state_id = fields.Char(string='Departamento ')
    ciudad_nacimiento = fields.Char(string='Ciudad')
    edad_string = fields.Char(compute='_compute_student_age', string='Edad',
                              readonly=True, help='Enter student age')

    edad = fields.Integer(compute='_compute_student_age', string='Edad',
                          readonly=True, help='Enter student age')
    tipo_documento = fields.Selection([('Cédula de Ciudadania', 'Cédula'), ('Tarjeta Identidad', 'Tarjeta Identidad'),
                                       ('Cédula Extranjeria', 'Cédula Extranjeria'),
                                       ('Registro Civil', 'Registro Civil de nacimiento (NUIP)'),
                                       ('Identificación Extranjera', 'Identificación Extranjeria'),
                                       ('Pasaporte', 'Pasaporte'), ('Certificado Cabildo', 'Certificado Cabildo')],
                                      string='Tipo Documento')
    num_documento = fields.Integer(string='N° Documento')
    rh = fields.Selection(
        [('O+', '0+'), ('0-', '0-'), ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('AB+', 'AB+'),
         ('AB', 'AB')], string='Tipo de Sangre')

    observaciones = fields.Text(string='Observaciones')
    afiliacion_salud = fields.Boolean(string='Afiliado al Sistema de salud')
    tipo_afiliacion = fields.Selection(
        [('N.A.', 'No aplica'), ('Contributivo', 'Contributivo'), ('Subsidiado', 'Subsidiado')],
        string='Tipo de afiliacion')
    entidad_salud = fields.Char(string='Nombre Entidad Salud - EPS')
    vacunas_covid = fields.Selection(
        [('Primera Dosis', 'Primera Dosis'), ('Esquema Completo ', 'Esquema Completo'), ('Sin Vacuna', 'Sin Vacuna')],
        string='Vacunación COVID')
    sexo = fields.Selection([('Masculino', 'Masculino'), ('Femenino', 'Femenino')], string='Sexo')

    afectado_violencia = fields.Boolean('Afectado por la violencia(Desplazamiento)',
                                        help='El niño esta incluido en la poblacion afectada por la violencia')
    discapacidad = fields.Selection(
        [('Ninguna', 'Ninguna'), ('Cognitiva', 'Cognitiva'), ('Comunicativa', 'Comunicativa'),
         ('Socio afectiva', 'Socio afectiva'), ('Sensorial', 'Sensorial'), ('Multideficit', 'Multideficit')],
        string='Discapacidad', help='Seleccione el tipo de dispacacidad si aplica', default='Ninguna')
    riesgo_social = fields.Boolean('Niño en Riesgo Social', help='El niño en condicion de riesgo')
    afrodescendiente = fields.Boolean('Grupo afrodescendiente o afrocolombiano', help='El niño es afrodescendiente')
    poblacion_rural = fields.Boolean('Habitantes de frontera y población rural dispersa',
                                     help='El niño abitantes de frontera y población rural')
    indigena = fields.Selection(
        [('Ninguno', 'Ninguno'), ('Nasa (Paéz)', 'Nasa (Paéz)'), ('Wayuu', 'Wayuu'), ('Embera', 'Embera'),
         ('Quillasinga', 'Quillasinga'), ('Senú', 'Senú'), ('Sinacuani', 'Sinacuani'), ('Yanoconas', 'Yanoconas'),
         ('Guanbianos', 'Guanbianos'), ('Ingas', 'Ingas'), ('Cañomomos', 'Cañomomos'), ('Awa', 'Awa'),
         ('Kwaiker', 'Kwaiker'), ('Coyaimas', 'Coyaimas'), ('Arhuacos', 'Arhuacos'), ('Pijaos', 'Pijaos'),
         ('Kichwas', 'Kichwas'), ('Miscas', 'Miscas'), ('Otro', 'Otro')], string='Grupo indigena origen',
        default='Ninguno')
    campesino = fields.Boolean('Campesino', help='El niño proviene de familia campesina')
    mestizos = fields.Boolean('ROM (gitanos), mestizos y raizales',
                              help='El niño pertenece a un grupo especial de poblacion cultural')
    lengua_extranjera = fields.Boolean('Niños con lengua extranjera', help='El niño habla lengua diferente a español')
    otro = fields.Boolean('Otro', help='Otras poblaciones')
    notas_diagnostico = fields.Text(string='Diagnóstico')
    estado = fields.Selection([('Matriculado', 'Matriculado'), ('Retirado', 'Retirado')], 'Estado',
                              default='Matriculado')

    done = fields.Boolean(string='Realizada', readonly=True)

    ingreso_fecha = fields.Date(string='Fecha de Ingreso')
    school_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one('hr.employee', 'Maestro', required=True, help='maestro Principal')
    maestro2 = fields.Many2one('hr.employee', 'Maestro', help='Maestro ')
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Formato Informe', required=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'Familiar')], string='Modalidad')

    jardin_previo = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Ha asistido a otro jardin?')
    vive_padres = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Vive con ambos Padres?')
    convivencia = fields.Char(string='¿Con quién vive?')
    tipo_familia = fields.Selection([('Conformada por Padre, Madre e hijos', 'Conformada por Padre, Madre e hijos'),
                                     ('Conformada por Otros familiares', 'Conformada por Otros familiares'), (
                                         'Conformada por solo uno de los padres e hijos',
                                         'Conformada por solo uno de los padres e hijos'), (
                                         'Conformada por una madre con sus hijos y un padre diferente con sus hijos',
                                         'Conformada por una madre con sus hijos y un padre diferente con sus hijos'),
                                     ('Madre cabeza de familia', 'Madre Cabeza de familia')], string='Tipo de Familia')
    cuidador = fields.Selection(
        [('Niñera', 'Niñera'), ('Vecino', 'Vecino'), ('Dueña de la casa', 'Dueña de la casa'), ('Familiar', 'Familiar'),
         ('Amigo(a)', 'Amigo(a)'), ('Solo los cuidadores', 'Solo los cuidadores'), ('Otro', 'Otro')],
        string='¿Quién cuida al niño?')
    perfil_familiar = fields.Selection(
        [('No Aplica', 'No Aplica'), ('Madre cabeza de Familia', 'Madre Cabeza de familia'),
         ('Situacion de Desplazamiento', 'Situacion de Desplazamiento'), ('Conflicto Armado', 'Conflicto armado'),
         ('Reinsertado', 'Reinsertado'), ('Desempleado', 'Desempleado'), ('Enfermedad', 'Enfermedad'),
         ('Analfabetismo', 'Analfabetismo'), ('Desnutricion', 'Desnutricion'), ('Adicciones', 'Adicciones'),
         ('Inasistencia Alimentaria', 'Inasistencia Alimentaria'), ('Carencia de Vivienda', 'Carencia Vivienda'),
         ('Población Migrante', 'Población Migrante'), ('Afectados Ola invernal', 'Afectados Ola invernal'),
         ('Otro', 'Otro')], string='Perfil familia:')
    estrato = fields.Selection([('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6')],
                               string='Estrato Socioeconomico')
    categ_sisben = fields.Selection([('SI', 'SI'), ('NO', 'NO')], string='¿Tiene Sisben?')

    # informacion de familias
    nombre_fam1 = fields.Char(string='Nombre Familiar')
    parentesco_fam1 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío'), ('Abuelo', 'Abuelo'), ('Hermano', 'Hermano'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo'), ('Compañero Únion Libre', 'Compañero Únion Libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco', help='Seleccione parentesco')
    tdocumento_fam1 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento')
    numdocumento_fam1 = fields.Integer("Documento", help='Documento Identidad')
    fnacimiento_fam1 = fields.Date("Fecha Nacimiento", help='Fecha de ingreso del colaborador')
    edad_fam1 = fields.Integer(compute='_compute_family_age', string='Edad', help='Edad del contacto', stored=True)
    nacionalidad_fam1 = fields.Char(string='Nacionalidad')
    direccion_fam1 = fields.Char(string='Dirección')
    telefono_fam1 = fields.Char(string='Teléfono')
    nivelestudio_fam1 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnologico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio',
        help='Seleccion el nivel de estudios del contacto')
    estadocivil_fam1 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Únion Libre', 'Únion Libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil', help='Seleccion el estado civil')

    nombre_fam2 = fields.Char(string='Nombre Familiar')
    parentesco_fam2 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío'), ('Abuelo', 'Abuelo'), ('Hermano', 'Hermano'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo'), ('Compañero Únion Libre', 'Compañero Únion Libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco', help='Seleccione parentesco')
    tdocumento_fam2 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento')
    numdocumento_fam2 = fields.Integer("Documento", help='Documento Identidad')
    fnacimiento_fam2 = fields.Date("Fecha Nacimiento", help='Fecha de ingreso del colaborador')
    edad_fam2 = fields.Integer(compute='_compute_family_age2', string='Edad', help='Edad del contacto', stored=True)
    nacionalidad_fam2 = fields.Char(string='Nacionalidad')
    direccion_fam2 = fields.Char(string='Dirección')
    telefono_fam2 = fields.Char(string='Teléfono')
    nivelestudio_fam2 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnologico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio',
        help='Seleccion el nivel de estudios del contacto')
    estadocivil_fam2 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Únion Libre', 'Únion Libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil', help='Seleccion el estado civil')

    cuenta_avances = fields.Integer(string='Cantidad Avances', compute='_cuenta_registro_avances')
    cuenta_alertas = fields.Integer(string='Cantidad Alertas', compute='_cuenta_registro_alertas')
    cuenta_documentos = fields.Integer(string='Cantidad Documentos', compute='_cuenta_registro_documentos')

    novedad_ids = fields.One2many('conectu_ninos.novedades', 'nino_noved_id', 'Familiares',
                                  help='Ingrese las novedades de registro del niño')
    documentacion_ids = fields.One2many('conectu_ninos.documentacion', 'nino_doc_id',
                                        'Documentacion de seguimiento al desarrollo ',
                                        help='Ingrese la informacion de desarrollo del equipo del centro')

    # datos de reingreso
    historial = fields.Integer('Número de retiros', compute="_compute_n_historial")

    creado = fields.Boolean('Campo para saber si fue creado por primera vez')
    school_old = fields.Char('De Cual centro viene')
    cuanto_duro = fields.Integer('Cuanto tiempo duro (Meses)')

    # campos del contacto en caso de ser diferente a los padres
    diferente_a_familia = fields.Boolean('Si es diferente a los familiares ingresados en la pestaña familia',
                                         default=False)
    tipo_contacto = fields.Selection(
        [('Emergencia', 'Emergencia'), ('Autorizado para retirar', 'Autorizado para retirar'), ('Ambos', 'Ambos')],
        'Tipo de contacto')
    nombre_contacto = fields.Char('Nombre del contacto')
    cedula_contacto = fields.Integer('Cédula del contacto')
    parentesco = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío'), ('Abuelo', 'Abuelo'), ('Hermano', 'Hermano'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo'), ('Compañero Únion Libre', 'Compañero Únion Libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco', help='Seleccione parentesco')
    direccion_contacto = fields.Char('Dirección del contacto')
    telefono_res_contacto = fields.Integer('Teléfono de residencia del contacto')
    telefono_cel_contacto = fields.Integer('Celular del contacto')
    direccion_trab_contacto = fields.Char('Dirección del trabajo del contacto')
    telefono_trab_contacto = fields.Integer('Teléfono del trabajo del contacto')
    correo_contacto = fields.Char('Correo electrónico del contacto')

    # campos comité
    madre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Madre:')
    padre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Padre:')
    observacion_comite = fields.Char('Observaciones')

    checklist_documentos_ids = fields.Many2many('conectu_ninos.checklist.documentos', string='Checklist Documentos')

    def name_get(self):
        result = []
        for rec in self:
            result.append((rec.id, rec.nombre + ' ' + rec.apellido))
            return result

    def _cuenta_registro_avances(self):
        for rec in self:
            count = self.env['conectu_ninos.avances'].search_count([('nino_avan_id', '=', rec.id)])
            rec.cuenta_avances = count

    def _cuenta_registro_alertas(self):
        for rec in self:
            count = self.env['conectu_ninos.alertas'].search_count([('nino_alerta_id', '=', rec.id)])
            rec.cuenta_alertas = count

    def _cuenta_registro_documentos(self):
        for rec in self:
            count = self.env['conectu_ninos.documentacion'].search_count([('nino_doc_id', '=', rec.id)])
            rec.cuenta_documentos = count

    @api.onchange('madre_gestante')
    def _onchange_isparent(self):
        """Onchange method for is parent"""
        if self.madre_gestante:
            self.control_prenatal = False

    @api.depends('nacimiento_fecha')
    def _compute_student_age(self):
        '''Method to calculate student age'''
        current_dt = datetime.date.today()
        for rec in self:
            rec.edad = 0
            rec.edad_string = 0
            fecha_nacimiento = rec.nacimiento_fecha
            if rec.nacimiento_fecha and rec.nacimiento_fecha < current_dt:
                edad = current_dt - fecha_nacimiento
                rec.edad = edad.days / 365
                rec.edad_string = rec.calcularEdad()

    @api.depends('fnacimiento_fam1')
    def _compute_family_age(self):
        '''Method to calculate student age'''
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad_fam1 = 0
            if rec.fnacimiento_fam1 and rec.fnacimiento_fam1 < current_dt:
                start = rec.fnacimiento_fam1
                age_calc = ((current_dt - start).days / 365)
                # Age should be greater than 0
                if age_calc > 0.0:
                    rec.edad_fam1 = age_calc

    @api.depends('fnacimiento_fam2')
    def _compute_family_age2(self):
        '''Method to calculate student age'''
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad_fam2 = 0
            if rec.fnacimiento_fam2 and rec.fnacimiento_fam2 < current_dt:
                start = rec.fnacimiento_fam2
                age_calc = ((current_dt - start).days / 365)
                # Age should be greater than 0
                if age_calc > 0.0:
                    rec.edad_fam2 = age_calc

# DEFINE COMPOARTAMIENTO SMART BUTTONS BOTONES
    def get_documentacion(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documentacion',
            'view_mode': 'tree,form',
            'res_model': 'conectu_ninos.documentacion',
            'domain': [('nino_doc_id', '=', self.id)],
            'context': {'default_nino_doc_id': self.id},
            'target': 'current'
        }

    def get_alertas(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Alertas',
            'view_mode': 'tree,form',
            'res_model': 'conectu_ninos.alertas',
            'domain': [('nino_alerta_id', '=', self.id)],
            'context': {'default_nino_alerta_id': self.id},
            'target': 'current'
        }

    def get_avances(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Avances en el Desarrollo',
            'view_mode': 'tree,form',
            'res_model': 'conectu_ninos.avances',
            'domain': [('nino_avan_id', '=', self.id)],
            'context': {'default_nino_avan_id': self.id},
            'target': 'current'
        }

# DEFINITION DE BOTONES DE SEGUIMIENTO
    def get_seguimientos_sonador0(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores0',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_sonador4(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores4',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_sonador7(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores7',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_exploradores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_exploradores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_caminadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_caminadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_aventureros(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_aventureros',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_investigadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_investigadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def get_seguimientos_madres(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Seguimiento en el Desarrollo',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_madres',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id},
            'target': 'current'
        }

    def retirar(self):
        self.ensure_one()
        edad = self.calcularEdad()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Retiro',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_retiro_form').id,
            'res_model': 'conectu_ninos.historial',
            'context': {'default_id_niño': self.id, 'default_school_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id, 'default_estado': 'Retiro',
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_fecha': datetime.date.today(), 'default_edad_retiro': str(edad)},
            'target': 'new'
        }

    def reingresar(self, ):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Reingreso',
            'view_mode': 'form',
            'res_model': 'conectu_ninos.historial',
            'view_id': self.env.ref('conectu_ninos.view_reingreso_form').id,
            'context': {'default_id_niño': self.id,
                        'default_school_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_estado': 'Reingreso',
                        'default_fecha': datetime.date.today()},
            'target': 'new',
        }

    def cambiar_grupo(self, ):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cambio de grupo',
            'view_mode': 'form',
            'res_model': 'conectu_ninos.historial',
            'view_id': self.env.ref('conectu_ninos.view_reingreso_form').id,
            'context': {'default_id_niño': self.id,
                        'default_school_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_estado': 'Cambio',
                        'default_fecha': datetime.date.today()},
            'target': 'new',
        }

    def get_historial(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Historial',
            'view_mode': 'tree',
            'res_model': 'conectu_ninos.historial',
            'domain': [('id_niño', '=', self.id)],
            'target': 'current'
        }

    def write(self, values):
        return super(children, self).write(values)

    @api.model
    def create(self, values):
        new_children = super(children, self).create(values)
        new_children.creado = True
        self.env["conectu_ninos.historial"].search([('id', '=', new_children.id)]).create(
            {'id_niño': new_children.id, 'estado': 'Matriculacion', 'school_id': new_children.school_id.id,
             'grupo_id': new_children.grupo_id.id, 'maestro1': new_children.maestro1.id,
             'formato_nivel': new_children.formato_nivel, 'fecha': new_children.ingreso_fecha,
             'modalidad': new_children.modalidad})

        return new_children

    def calcularEdad(self):
        fecha_nacimiento = self.nacimiento_fecha
        fecha_actual = datetime.date.today()
        meses_edad = fecha_actual - fecha_nacimiento
        meses, años = math.modf(meses_edad.days / 365)
        edad = str(int(años)) + " Años y " + str(int(meses * 10)) + " Meses"
        return edad

    def _compute_n_historial(self):
        for rec in self:
            count = self.env['conectu_ninos.historial'].search_count([('id_niño', '=', rec.id)])
            rec.historial = count

class NovedadesRegistro(models.Model):
    _name = 'conectu_ninos.novedades'
    _description = 'Registro de novedades de Matricula'

    nino_noved_id = fields.Many2one('conectu_ninos.children', 'contacto', help='Informacion Desarrollo del equipo')
    novedad = fields.Selection([('Accidente', 'Accidente'), ('Otro', 'Otro'), ('Ausencia', 'Ausencia')], 'Tipo Novedad',
                               help='Clasificación de la novedad del niño')
    fecha_novedad = fields.Date(string='Fecha de Novedad')
    clasificacion = fields.Selection(
        [('Caída', 'Caída'), ('Golpes', 'Golpes'), ('Cortaduras', 'Cortaduras'), ('Raspaduras', 'Raspaduras'),
         ('Mordeduras', 'Mordeduras'), ('Quemaduras con líquido', 'Quemaduras con líquido'), (
             'Introducción de elementos pequeños(oído, nariz, otros)',
             'Introducción de elementos pequeños(oído, nariz, otros)'), ('Otras Causas', 'Otras Causas')],
        'Clasificacion',
        help='Clasificación de la novedad del niño')
    text_otros = fields.Text('Otro (Cual?)')


#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100





class DocumentacionNinos(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_ninos.documentacion"
    _description = "Documentacion de seguimiento del niño"

    nino_doc_id = fields.Many2one('conectu_ninos.children', 'Categoria', help='Informacion Desarrollo del equipo')
    name = fields.Char(string='Titulo', help='Titulo del documento')
    fecha_documento = fields.Date(string='Fecha de Documento')
    documento_adjunto = fields.Binary(string='Archivo')
    document_name1 = fields.Char(string="File Name")


class Alertas(models.Model):
    _name = "conectu_ninos.alertas"
    _description = "Seguimiento Alertas del niño"
    _rec_name = 'id'

    nino_alerta_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Informacion alertas del niño')
    fecha_alerta = fields.Date(string='Fecha Alerta', help='Informacion de desarrollo del equipo del centro')
    # mes = fields.Selection([('Enero', 'Enero'),('Febrero','Febrero'),('Marzo','Marzo'),('Abril','Abril'),('Mayo','Mayo'),('Junio','Junio'),('Julio','Julio'),('Agosto','Agosto'),('Septiembre','Septiembre'),('Octubre','Octubre'),('Noviembre','Noviembre'),('Diciembre','Diciembre')],'Mes',  help='Mes cuando se identificó la alerta ')
    # dimension_alerta = fields.Selection([('Dimensión Cognitiva', 'Dimensión Cognitiva'),('Dimensión Corporal','Dimensión Corporal'),('Dimensión Socio-Afectiva','Dimensión Socio-Afectiva'),('Dimensión Comunicativa','Dimensión Comunicativa'),('Dimensión Creativa','Dimensión Creativa')],'Alerta en el Desarrollo',  help='Seleccione la dimensión asociada')
    alerta_cognitiva = fields.Boolean('Dimensión Cognitiva', help='Habilita los campos para madre gestante')
    alerta_corporal = fields.Boolean('Dimensión Corporal', help='Habilita los campos para madre gestante')
    alerta_comunicativa = fields.Boolean('Dimensión Comunicativa', help='Habilita los campos para madre gestante')
    alerta_socioafectiva = fields.Boolean('Dimensión Socio-Afectiva', help='Habilita los campos para madre gestante')
    alerta_creativa = fields.Boolean('Dimensión Creativa', help='Habilita los campos para madre gestante')

    # dim_alerta_ids = fields.Many2many('conectu_ninos.dimensiones', string="many2many_tags")
    profesional = fields.Many2one('hr.employee', 'Profesional Psicosocial', required=True,
                                  help='profesional Equipo Psicosocial', domain="[('department_id','=',3)]")
    estado_alerta = fields.Selection([('Abierto', 'Abierto'), ('Cerrado', 'Cerrado')], 'Estado',
                                     help='Estado de la alerta', default='Abierto')
    descripcion = fields.Text(string='Descripción de la alerta')
    estrategia = fields.Text(string='Estrategias Apoyo Pedagógico')
    n_seguimientos = fields.Integer('N° de seguimientos realizados')
    n_inasistencia = fields.Integer('N° de inasistencias')
    n_sesiones = fields.Integer('N° de sesiones realizadas')
    resumen = fields.Text('Resumen del proceso')
    evaluacion = fields.Text('Evaluación de los resultados')
    motivo = fields.Text('Motivo del cierre')
    fecha_cierre = fields.Date('Fecha del cierre')

    def cerrar_alerta(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cerrar alerta',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_cerrar_alerta_form_wizard').id,
            'res_model': 'cerrar.alerta',
            'context': {'default_fecha_cierre': datetime.date.today(), 'default_alerta_id': self.id},
            'target': 'new'
        }





class Avances(models.Model):
    _name = "conectu_ninos.avances"
    _description = "Avance en el desarrollo del niño"
    _rec_name = 'id'

    nino_avan_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Informacion avances del niño')
    # nivel_avance = fields.Many2one('conectu_ninos.children.','Niño Asociado', help='Informacion alertas del niño')
    # periodo_id = fields.Many2one('conectu_centros.periodos', 'Periodo', required=True, help='Periodo academico asignado')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    centro = fields.Many2one('conectu_centros.school', 'Centro aeioTU', related='nino_avan_id.school_id', tracking=True,
                             store=True,
                             help='Centro asignado al niño')
    nivel = fields.Selection(
        [('Madre Gestantes', 'Madre Gestantes'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nivel',
        related='nino_avan_id.formato_nivel', tracking=True, store=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro', related='nino_avan_id.maestro1', store=True, help='Maestro')
    maestro2 = fields.Many2one('hr.employee', 'Maestro', related='nino_avan_id.maestro2', tracking=True, store=True,
                               help='Maestro ')

    dim_cognitiva = fields.Text(string='Dimensión Cognitiva')
    dim_comunicativa = fields.Text(string='Dimensión Comunicativa')
    dim_socio_afectiva = fields.Text(string='Dimensión Afectiva')
    dim_corporal = fields.Text(string='Dimensión Corporal')
    dim_movimiento = fields.Text(string='Dimensión Movimiento')
    dim_creativa = fields.Text(string='Dimensión Creativa')


# CLASES DEFINICION DE REPORTES
class NinoReport(models.AbstractModel):
    _name = 'report.conectu_ninos.report_form'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_form')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.children'],
            'docs': self.env['conectu_ninos.children'].browse(docids)
        }


class AlertaReport(models.AbstractModel):
    _name = 'report.conectu_ninos.report_alerta'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_alerta')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.alertas'],
            'docs': self.env['conectu_ninos.alertas'].browse(docids)
        }


class ReportAlertaCerrada(models.AbstractModel):
    _name = 'report.conectu_ninos.report_alerta_cerrada'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        for doc in docids:
            if self.env['conectu_ninos.alertas'].search([('id', '=', doc)]).estado_alerta != 'Cerrado':
                docids.remove(doc)
        report = report_obj._get_report_from_name('conectu_ninos.report_alerta_cerrada')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.alertas'],
            'docs': self.env['conectu_ninos.alertas'].browse(docids)
        }

class AvanceReport(models.AbstractModel):
    _name = 'report.conectu_ninos.report_avance'

    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('conectu_ninos.report_avance')
        return {
            'doc_ids': docids,
            'doc_model': self.env['conectu_ninos.avances'],
            'docs': self.env['conectu_ninos.avances'].browse(docids)
        }


class Historial(models.Model):
    _name = "conectu_ninos.historial"
    _description = "Historial de los retiros del niño"

    id_niño = fields.Many2one('conectu_ninos.children', 'Niño', required=True)
    fecha = fields.Date('Fecha de retiro o reingreso')
    motivo_retiro = fields.Selection([('Grado', 'Grado'), ('Cambio de domicilio', 'Cambio de domicilio'),
                                      ('Traslado de institucion', 'Traslado de sustitución'),
                                      ('Inasistencia recurrente', 'Inasistencia recurrente'),
                                      ('Retiro voluntario', 'Retiro voluntario'), ('Alto costo', 'Alto costo'),
                                      ('Enfermedad', 'Enfermedad'),
                                      ('Cambio de modalidad', 'Cambio de modalidad'), ('Otro', 'Otro')],
                                     'Motivo del retiro')
    school_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one('hr.employee', 'Maestro', required=True, help='maestro Principal')
    school_id_new = fields.Many2one('conectu_centros.school', 'Nuevo Centro aeioTU',
                                    help='School of the following standard')
    grupo_id_new = fields.Many2one('conectu_centros.grupos', 'Nuevo Grupo',
                                   help='School of the following standard')
    maestro1_new = fields.Many2one('hr.employee', 'Nuevo Maestro', help='Nuevo Maestro')
    formato_nivel_new = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nivel de informe', )
    edad_retiro = fields.Text('Edad a la que se retira')
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nivel de informe',
        required=True)
    seguimiento = fields.Selection(
        [('Informes', 'Informes'), ('Avances', 'Avances'), ('Alertas', 'Alertas'), ('Documentacion', 'Documentación'),
         ('Otro', 'Otro')])

    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'Familiar')], string='Modalidad')
    estado = fields.Selection(
        [('Reingreso', 'Reingreso'), ('Retiro', 'Retiro'), ('Cambio', 'Cambio'), ('Matriculacion', 'Matriculación')],
        'Estado', )

    @api.model
    def create(self, values):
        historial = super(Historial, self).create(values)
        if historial.estado == 'Retiro':
            historial.id_niño.estado = 'Retirado'
        elif historial.estado == 'Reingreso':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'modalidad': historial.modalidad})
            historial.id_niño.estado = 'Matriculado'
        elif historial.estado == 'Cambio':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'modalidad': historial.modalidad})

        return historial


class ChecklistDocumentos(models.Model):
    _name = "conectu_ninos.checklist.documentos"
    _description = "Checklist de los documentos necesarios del niño"

    ninos_ids = fields.Many2many('conectu_ninos.children', string='Niños')
    entregado = fields.Boolean('Entregado?')
    tipo = fields.Char('Tipo')
    documento_soporte = fields.Char('Docuemento de soporte')
