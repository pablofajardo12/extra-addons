<<<<<<< HEAD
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
import pandas as pd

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
    _rec_name = 'nombre_completo'

    # _order = "is_off_balance, code, company_id"
    # _check_company_auto = True

    @api.model
    def fields_get(self, fields=None):
        fields_to_hide = ['message_needaction', 'activity_ids', 'activity_exception_decoration', 'activity_state',
                          'activity_type_icon', 'message_attachment_count', 'message_follower_ids',
                          'message_channel_ids', 'message_partner_ids', 'activity_exception_icon', 'message_is_follower',
                          'message_main_attachment_id', 'message_has_error', 'message_ids', 'my_activity_date_deadline',
                          'activity_date_deadline', 'activity_summary', 'activity_type_id', 'message_needaction_counter',
                          'message_has_error_counter', 'done', 'activity_user_id', 'message_has_sms_error',
                          'message_unread', 'message_unread_counter', ]
        res = super(children, self).fields_get()
        for field in fields_to_hide:
            res[field]['exportable'] = False
        return res

    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('conectu_ninos', 'static/src/img', 'avatar.jpg')
        return base64.b64encode(open(image_path, 'rb').read())

    foto = fields.Binary('Foto', default=_default_image, help='Adjunte Fotografia')
    nombre = fields.Char(string='Nombres', required=True)
    apellido = fields.Char(string='Apellidos', required=True)
    apellido2 = fields.Char(string='Apellidos prueba texto', required=False, default="prueba")
    nombre_con_apellidos = fields.Char(string='campo computado prueba', compute='_compute_nombre_completo', store='True')
    nombre_completo = fields.Char('Nombre completo', compute="_compute_name")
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
    nacionalidad = fields.Many2one('res.country', string='Nacionalidad')
    country_id = fields.Many2one('res.country', string='Pais Nacimiento')
    state_id = fields.Many2one('res.country.state', string='Departamento')
    ciudad_nacimiento = fields.Many2one('res.city', string='Ciudad')
    edad_string = fields.Char(compute='_compute_student_age', string='Edad',
                              readonly=True, help='Enter student age')


    edad = fields.Integer(compute='_compute_student_age', string='Edad (Años)',
                          readonly=True, help='Enter student age')
    tipo_documento = fields.Selection([('Cédula de Ciudadania', 'Cédula'), ('Tarjeta Identidad', 'Tarjeta Identidad'),
                                       ('Cédula Extranjeria', 'Cédula Extranjeria'),
                                       ('Registro Civil', 'Registro Civil de nacimiento (NUIP)'),
                                       ('Identificación Extranjera', 'Identificación Extranjeria'),
                                       ('Pasaporte', 'Pasaporte'), ('Certificado Cabildo', 'Certificado Cabildo')],
                                      string='Tipo Documento')
    num_documento = fields.Float(string='N° Documento', group_operator=False)
    rh = fields.Selection(
        [('O+', 'O+'), ('O-', 'O-'), ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('AB+', 'AB+'),
         ('AB', 'AB')], string='Tipo de Sangre')

    observaciones = fields.Text(string='Observaciones')
    afiliacion_salud = fields.Boolean(string='Afiliado al Sistema de salud')
    tipo_afiliacion = fields.Selection(
        [('N.A.', 'No aplica'), ('Contributivo', 'Contributivo'), ('Subsidiado', 'Subsidiado')],
        string='Tipo de afiliación')
    entidad_salud = fields.Char(string='Nombre Entidad Salud - EPS')
    vacunas_covid = fields.Selection(
        [('Primera Dosis', 'Primera Dosis'), ('Esquema Completo ', 'Esquema Completo'), ('Sin Vacuna', 'Sin Vacuna')],
        string='Vacunación COVID')
    sexo = fields.Selection([('Masculino', 'Masculino'), ('Femenino', 'Femenino')], string='Sexo')
    es_restriccion_alimentaria = fields.Boolean(string='Restriccion Alimentaria')
    restriccion_alimentaria = fields.Char(string='¿Cuál?')
    soporte_restriccion_alimentaria = fields.Binary(string='Soporte')

    afectado_violencia = fields.Boolean('Afectado por la violencia(Desplazamiento)',
                                        help='El niño esta incluido en la poblacion afectada por la violencia')
    discapacidad = fields.Selection(
        [('Ninguna', 'Ninguna'), ('Cognitiva', 'Cognitiva'), ('Comunicativa', 'Comunicativa'),
         ('Socio afectiva', 'Socio afectiva'), ('Sensorial', 'Sensorial'), ('Multideficit', 'Multidéficit')],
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
         ('Kichwas', 'Kichwas'), ('Miscas', 'Miscas'), ('Otro', 'Otro')], string='Grupo indígena origen',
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
                                help='School of the following standard', domain=lambda self: [
            ('company_id', 'in', self._context.get('allowed_company_ids', []))])
    company_id = fields.Many2one('res.company', string="Centro", related='school_id.company_id')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one(related='grupo_id.maestro', string='Maestro 1', required=True, help='maestro Principal',
                               readonly=True)
    maestro2 = fields.Many2one(related='grupo_id.maestro2', string='Maestro 2', help='Maestro ', readonly=True)
    #Se cambia solo string de selection para temas solicitados por fula (08/2024)
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Informe periódico (0-3 meses)'), ('Soñadores 4-6', 'Informe periódico (4-6 meses)'),
         ('Soñadores 7-12', 'Informe periódico (7-12 meses)'), ('Caminadores', 'Informe periódico 1 a 2 años'), ('Exploradores', 'Informe periódico 2 a 3 años'),
         ('Aventureros', 'Informe periódico 3 a 4 años'), ('Investigadores', 'Informe periódico 4 a 5 años ')], string='Tipo de Informe', required=True)
    modalidad = fields.Selection(related='grupo_id.modalidad', string='Modalidad',
                                 readonly=True)
    periodo = fields.Many2one(related='grupo_id.periodo_id', string='Periodo')
    jardin_previo = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Ha asistido a otro jardín?')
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
    vulnerabilidad_familia = fields.Many2many(        
        comodel_name='conectu_ninos.vulnerabilidad_familia', string='Perfil  vulnerabilidad familia:'
    )
    text_otros_is_visible = fields.Boolean(compute='_compute_visibility')

    conocimiento_jardin = fields.Selection([('red_social','Redes Sociales'),('familiar','Familiar'),('colaborador','Colaborador del Jardín'), ('evento','Evento del Jardín'), 
    ('otro,','Otro, ¿Cual?')],string='¿Cómo se enteró del jardín?')
    text_detalle_conocimiento = fields.Text('Detalle')
    
    perfil_familiar = fields.Selection(
        [('No Aplica', 'Ninguno'), ('Madre cabeza de Familia', 'Madre/Padre cabeza de familia  '),
         ('Situación de Desplazamiento', 'Situación o víctima de desplazamiento forzado'), ('Conflicto Armado', 'Víctima de Conflicto armado  '),
         ('Reinsertado', 'Reinsertado'), ('Desempleado', 'Cuidadores en situación de Desempleo '), ('Enfermedad', 'Cabeza de hogar sufre de alguna enfermedad'),
         ('Analfabetismo', 'Cuidadores con analfabetismo'), ('Desnutricion', 'Cuidadores con Desnutrición'), ('Adicciones', 'Cuidadores con Adicciones'),
         ('Inasistencia Alimentaria', 'Inasistencia Alimentaria'), ('Carencia de Vivienda', 'Carencia de Vivienda'),
         ('Población Migrante', 'Población Migrante'), ('Afectados Ola invernal', 'Afectados Ola invernal'),('violencia intrafamiliar', 'Posible o confirmada violencia intrafamiliar '),
         ('Discapacidad','Situación de discapacidad de uno de los cuidadores'), ('Habilidad calle','Cuidadores con habitabilidad en calle'),
         ('Zona de tolerancia','Cuidadores con habitabilidad en zonas de tolerancia'),('sancion judicial','Cuidadores con sanción judicial'),('Otro', 'Otro')], string='Perfil  vulnerabilidad familia:')
    #Campo de texto para cuando se seleccione Otro
    text_otros_perfil_fam = fields.Text('Otro ¿Cuál?')
    estrato = fields.Selection([('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6')],
                               string='Estrato Socioeconómico')
    categ_sisben = fields.Selection([('SI', 'SI'), ('NO', 'NO')], string='¿Tiene Sisben?')

    # informacion de familias
    nhermanos = fields.Integer('Número de hermanos', compute="_compute_hermanos")
    nombre_fam1 = fields.Char(string='Nombre Familiar 1')
    parentesco_fam1 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco Familiar 1', help='Seleccione parentesco')
    tdocumento_fam1 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento familiar 1')
    numdocumento_fam1 = fields.Float('Documento Identidad familiar 1', help='Documento Identidad familiar 1')
    fnacimiento_fam1 = fields.Date("Fecha Nacimiento familiar 1", help='Fecha de ingreso del familiar 1')
    edad_fam1 = fields.Integer(compute='_compute_family_age', string='Edad familiar 1', help='Edad del familiar 1', stored=True)
    nacionalidad_fam1 = fields.Many2one('res.country', string='Nacionalidad familiar 1')
    direccion_fam1 = fields.Char(string='Dirección familiar 1')
    telefono_fam1 = fields.Char(string='Teléfono familiar 1')
    nivelestudio_fam1 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio familiar 1',
        help='Seleccion el nivel de estudios del contacto')
    correo_fam1 = fields.Char('Correo familiar(1)')
    estadocivil_fam1 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil familiar 1', help='Seleccion el estado civil')
    autoriza_fotografias = fields.Selection([('si', 'Si'), ('no', 'No')], string='¿Autoriza la toma fotográfica y de video?')

    nombre_fam2 = fields.Char(string='Nombre Familiar 2')
    parentesco_fam2 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco familiar 2', help='Seleccione parentesco')
    tdocumento_fam2 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento familiar 2')
    numdocumento_fam2 = fields.Float("Documento familiar 2", help='Documento Identidad familiar 2',)
    fnacimiento_fam2 = fields.Date("Fecha Nacimiento familiar 2", help='Fecha de ingreso del familiar 2')
    edad_fam2 = fields.Integer(compute='_compute_family_age2', string='Edad familiar 2', help='Edad del familiar 2', stored=True)
    nacionalidad_fam2 = fields.Many2one('res.country', string='Nacionalidad familiar 2')
    direccion_fam2 = fields.Char(string='Dirección familiar 2')
    telefono_fam2 = fields.Char(string='Teléfono familiar 2')
    nivelestudio_fam2 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio familiar 2',
        help='Seleccion el nivel de estudios del familiar 2')
    estadocivil_fam2 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil familiar 2', help='Seleccion el estado civil')
    correo_fam2 = fields.Char('Correo familiar(2)')

    # contacto de emergencia
    nombre_fam3 = fields.Char(string='Nombre Contacto emergencia')
    parentesco_fam3 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco (cont. emergencia)', help='Seleccione parentesco')
    tdocumento_fam3 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento cont. emergencia')
    numdocumento_fam3 = fields.Float("Documento Identidad cont. emergencia", help='Documento Identidad cont. emergencia')
    fnacimiento_fam3 = fields.Date("Fecha Nacimiento cont. emergencia", help='Fecha de ingreso del cont. emergencia')
    edad_fam3 = fields.Integer(compute='_compute_family_age3', string='Edad cont. emergencia', help='Edad del contacto', stored=True)
    nacionalidad_fam3 = fields.Many2one('res.country', string='Nacionalidad cont. emergencia')
    direccion_fam3 = fields.Char(string='Dirección cont. emergencia')
    telefono_fam3 = fields.Char(string='Teléfono cont. emergencia')
    nivelestudio_fam3 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio cont. emergencia',
        help='Seleccion el nivel de estudios del contacto')
    estadocivil_fam3 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil cont. emergencia', help='Seleccion el estado civil')
    correo_fam3 = fields.Char('Correo familiar(3)')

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
    school_old = fields.Char('¿De Cuál centro viene?')
    cuanto_duro = fields.Integer('¿Cuánto tiempo duro? (Meses)')

    # campos comité
    madre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Madre:')
    padre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Padre:')
    tipo_comite = fields.Char('Tipo de comité')
    estado_nutricional = fields.One2many("estado.nutricional", "nino_id")
    centro_privado = fields.Boolean("Centro privado", compute='_centro_privado')
    jornada = fields.Selection(selection=[('media', 'Media Jornada (7:30am - 12pm)'), ('completa', 'Jornada Completa (7:30am - 3pm)'),
                                          ('extendida', 'Jornada Extendida (7:30am - 5pm)')], string="Jornada")
    tarifa_mensual = fields.Float('Tarifa mensual')
    referido = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Referido")
    almuerzo = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Almuerzo diario")
    desayuno = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Desayuno diario")
    extracurricular = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Extracurriculares")
    tipo_extracurricular = fields.Char("Tipo de extracurricular")
    responsable_pago = fields.Char("Responsable Pago")
    codigo_responsable = fields.Char("Codigo Responsable")
    grupo_sisben = fields.Selection(selection=[('A', 'A'), ('B', 'B'),
                                               ('C', 'C'), ('D', 'D')],
                                    string="Categoría del sisben")
    numero_sisben = fields.Many2one('nivel.sisben', string="Nivel de sisben")
    nombre_cat_sisben = fields.Char('Nombre categoría del sisben', compute='_compute_clasificacion_sisben')
    archivo = fields.Binary("Archivo de cargue masivo")
    nombre_archivo = fields.Char("Nombre del archivo")

    register_history_line_ids = fields.One2many('conectu_ninos.register.history.line', 'children_id', string='Historial de registros')

    #Costos
    tarifa_detalle_anio_ids = fields.One2many('children.tarifa', 'children_id', string='Detalles de la Tarifa Anual', domain=[('tipo_tarifa', '=', 'anual')], context={'default_tipo_tarifa': 'anual'})

    tarifa_detalle__mes_ids = fields.One2many('children.tarifa', 'children_id', string='Detalles de la Tarifa Mesual',domain=[('tipo_tarifa', '=', 'mensual')], context={'default_tipo_tarifa': 'mensual'})



    @api.depends('vulnerabilidad_familia')
    def _compute_visibility(self):
        for rec in self:
            rec.text_otros_is_visible = 'Otro' in rec.vulnerabilidad_familia.mapped('name')

    def apply(self):
        if self.archivo:
            if str(self.nombre_archivo).endswith(('xlsx', 'xlsm', 'xlsb', 'xltx', 'csv', 'XLSX', 'CSV')):
                try:
                    f = base64.decodestring(self.archivo)
                    dataframe2 = pd.read_excel(f, sheet_name=None, names=['codigo_centro', 'apellidos', 'nombres',
                                                                          'documento', 'fecha', 'peso',
                                                                          'talla', 'resultado'])
                    lineas_leidas = []
                    lineas_no_leidas = []
                    for key in dataframe2:
                        for index in dataframe2[key].index:
                            documento = dataframe2[key]['documento'][index]
                            id_centro = int(dataframe2[key]['codigo_centro'][index])
                            nino_id = self.env["conectu_ninos.children"].search([('num_documento', 'ilike', documento),
                                                                                 ('school_id', '=', id_centro)])
                            if nino_id:
                                vals = []
                                vals.append({'nino_id': nino_id.id,
                                             'fecha': dataframe2[key]['fecha'][index],
                                             'peso': dataframe2[key]['peso'][index],
                                             'talla': dataframe2[key]['talla'][index],
                                             'resultado': dataframe2[key]['resultado'][index]})
                                self.env["estado.nutricional"].create(vals)
                                lineas_leidas.append(index)
                            else:
                                lineas_no_leidas.append(index)
                except (ValueError, ValidationError) as e:
                    if str(e) == 'Number of passed names did not match number of header fields in the file':
                        raise ValidationError("El numero de columnas del archivo no concuerda con las"
                                              " columnas esperadas")
                    else:
                        raise ValidationError("No se pudo leer el archivo")
        else:
            raise ValidationError("Debe cargar un archivo")
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'message': _("Se guardo con éxito."),
            }
        }

    @api.model
    def default_get(self, fields_list):
        res = super(children, self).default_get(fields_list)
        documentos = self.env["conectu_ninos.checklist.documentos"].search([])
        vals = []
        for documento in documentos:
            vals.append((0, 0, {'documento_id': documento}))
        res.update({'checklist_documentos_ids': vals})

        return res

    checklist_documentos_ids = fields.One2many('lineas.documentos', 'niño_id', string='Checklist Documentos')

    # def name_get(self):
    #     result = []
    #     for rec in self:
    #         result.append((rec.id, rec.nombre + ' ' + rec.apellido))
    #         return result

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
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad = 0
            rec.edad_string = '0'
            fecha_nacimiento = rec.nacimiento_fecha
            if rec.nacimiento_fecha and rec.nacimiento_fecha < current_dt:
                edad = current_dt - fecha_nacimiento
                rec.edad = edad.days / 365
                rec.edad_string = rec.calcularEdad(current_dt)

    def _compute_nombre_completo(self):
        for rec in self:
            apellido2 = rec.apellido2 if rec.apellido2 else ''
            rec.nombre_con_apellidos = rec.nombre + ' ' + rec.apellido + ' ' + apellido2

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

    @api.depends('fnacimiento_fam3')
    def _compute_family_age3(self):
        '''Method to calculate student age'''
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad_fam3 = 0
            if rec.fnacimiento_fam3 and rec.fnacimiento_fam3 < current_dt:
                start = rec.fnacimiento_fam3
                age_calc = ((current_dt - start).days / 365)
                # Age should be greater than 0
                if age_calc > 0.0:
                    rec.edad_fam3 = age_calc

    # DEFINE COMPOARTAMIENTO SMART BUTTONS BOTONES
    def get_documentacion(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documentación',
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
            'context': {'default_nino_alerta_id': self.id, 'default_centro_id': self.school_id.id, 'default_grupo_id': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id, 'default_edad': self.edad_string},
            'target': 'current'
        }

    def get_avances(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Avances en el Aprendizaje',
            'view_mode': 'tree,form',
            'res_model': 'conectu_ninos.avances',
            'domain': [('nino_avan_id', '=', self.id)],
            'context': {'default_nino_avan_id': self.id, 'default_centro_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id, 'default_nivel': self.formato_nivel,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_edad': self.edad_string},
            'target': 'current'
        }

    # DEFINITION DE BOTONES DE SEGUIMIENTO
    def get_seguimientos_sonador0(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 0-3)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores0',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_0_search').id, 'search'],
        }

    def get_seguimientos_sonador4(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 4-6)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores4',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_4_search').id, 'search'],
        }

    def get_seguimientos_sonador7(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 7-12)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores7',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_7_search').id, 'search'],
        }

    def get_seguimientos_exploradores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Exploradores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_exploradores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_exploradores_search').id, 'search'],
        }

    def get_seguimientos_caminadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Caminadores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_caminadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_caminadores_search').id, 'search'],
        }

    def get_seguimientos_aventureros(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Aventureros)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_aventureros',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_aventureros_search').id, 'search'],
        }

    def get_seguimientos_investigadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Investigadores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_investigadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_investigadores_search').id, 'search'],
        }

    def get_seguimientos_madres(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informe mensual madre gestante',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_madres',
            'domain': [('madre_seg_id', '=', self.id)],
            'context': {'default_madre_seg_id': self.id, 'default_fecha_seguimiento': fields.Date.today(),
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_madres_search').id, 'search'],
        }

    def retirar(self):
        self.ensure_one()
        fecha_actual = fields.Date.today()
        edad = self.calcularEdad(fecha_actual)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Retiro',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_retiro_form').id,
            'res_model': 'conectu_ninos.historial',
            'context': {'default_id_niño': self.id, 'default_school_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id, 'default_estado_new': 'Retiro',
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_maestro2': self.maestro2.id,
                        'default_periodo': self.periodo.id,
                        'default_modalidad': self.modalidad,
                        'default_fecha': fields.Date.today(), 'default_edad_retiro': str(edad)},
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
                        'default_periodo': self.periodo.id,
                        'default_modalidad': self.modalidad,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_maestro2': self.maestro2.id,
                        'default_estado_new': 'Reingreso',
                        'default_fecha': fields.Date.today()},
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
                        'default_periodo': self.periodo.id, 'default_modalidad': self.modalidad,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_estado_new': 'Cambio', 'default_maestro2': self.maestro2.id,
                        'default_fecha': fields.Date.today()},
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
            'target': 'current',
            'view_id': self.env.ref('conectu_ninos.view_historial_all_tree').id,
        }

    def write(self, values):
        return super(children, self).write(values)

    @api.model
    def create(self, values):
        if values.get('tipo_documento'):
            existe = self.env['conectu_ninos.children'].search_count([('tipo_documento', '=', values.get('tipo_documento')),
                                                                      ('num_documento', '=', values.get('num_documento'))])

            if existe > 0:
                raise ValidationError(_("El niño o madre gestante ya existe en el sistema."))
        new_children = super(children, self).create(values)
        new_children.creado = True
        self.env["conectu_ninos.historial"].search([('id', '=', new_children.id)]).create(
            {'id_niño': new_children.id, 'estado_new': 'Matriculacion', 'school_id': new_children.school_id.id,
             'grupo_id': new_children.grupo_id.id, 'maestro1': new_children.maestro1.id,
             'formato_nivel': new_children.formato_nivel, 'fecha': new_children.ingreso_fecha,
             'modalidad': new_children.modalidad, 'maestro2': new_children.maestro2.id,
             'periodo': new_children.periodo.id})

        return new_children

    def calcularEdad(self, fecha):
        fecha_nacimiento = self.nacimiento_fecha
        edad_dif = relativedelta(fecha, fecha_nacimiento)
        edad = str(edad_dif.years) + " Años y " + str(edad_dif.months) + " Meses"  # str(int(meses * 10)) + " Meses"
        return edad

    def _compute_n_historial(self):
        for rec in self:
            count = self.env['conectu_ninos.historial'].search_count([('id_niño', '=', rec.id)])
            rec.historial = count

    @api.onchange('school_id')
    def _onchange_school_id(self):
        list_grupos = self.env.user.grupo_id.ids
        list_string = ",".join(map(str, list_grupos))
        dominio_grupo = "[('centro_gru_id', '=', " + str(self.school_id.id) + "), ('estado', '=', 'activo'), ('id', 'in', [" + list_string + "])]"
        return {'domain': {'grupo_id': dominio_grupo}}

    @api.depends('nombre', 'apellido')
    def _compute_name(self):
        for rec in self:
            rec.nombre_completo = '%s %s' % (rec.nombre, rec.apellido)

    @api.depends('parentesco_fam1', 'parentesco_fam2')
    def _compute_hermanos(self):
        parentesco_fam1 = self.parentesco_fam1
        parentesco_fam2 = self.parentesco_fam2
        ndoc_fam1 = self.numdocumento_fam1
        ndoc_fam2 = self.numdocumento_fam2
        self.nhermanos = 0
        # if parentesco_fam1 == 'Madre' or parentesco_fam2 == 'Madre' or parentesco_fam1 == 'Padre' or parentesco_fam2 == 'Padre':
        #     if ndoc_fam1 != 0 and ndoc_fam2 != 0:
        #         hermanos = self.env['conectu_ninos.children'].read_group([
        #             '|', '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam1', '=', ndoc_fam2),
        #             '|', ('numdocumento_fam2', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam2),
        #             ('id', '!=', self.id if type(self.id) == int else self.id.origin)], fields=['nombre'],
        #             groupby=['nombre'])
        #         self.nhermanos = len(hermanos)
        #     else:
        #         if ndoc_fam1 != 0:
        #             hermanos = self.env['conectu_ninos.children'].read_group([
        #                 '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
        #                 ('id', '!=', self.id if type(self.id) == int else self.id.origin)],
        #                 fields=['nombre'],
        #                 groupby=['nombre'])
        #             self.nhermanos = len(hermanos)
        #         elif ndoc_fam2 != 0:
        #             hermanos = self.env['conectu_ninos.children'].read_group([
        #                 '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
        #                 ('id', '!=', self.id if type(self.id) == int else self.id.origin)],
        #                 fields=['nombre'],
        #                 groupby=['nombre'])
        #             self.nhermanos = len(hermanos)
        self.nhermanos = len(self.buscarHermanos(self))

    def buscarHermanos(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Madre' or parentesco_fam2 == 'Madre' or parentesco_fam1 == 'Padre' or parentesco_fam2 == 'Padre':
            if ndoc_fam1 != 0 and ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam1', '=', ndoc_fam2),
                    '|', ('numdocumento_fam2', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
            else:
                if ndoc_fam1 != 0:
                    hermanos = self.env['conectu_ninos.children'].search([
                        '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                        ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

                elif ndoc_fam2 != 0:
                    hermanos = self.env['conectu_ninos.children'].search([
                        '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                        ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def buscarHermanosPadre(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Padre':
            if ndoc_fam1 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
        elif parentesco_fam2 == 'Padre':
            if ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def buscarHermanosMadre(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Madre':
            if ndoc_fam1 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
        elif parentesco_fam2 == 'Madre':
            if ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def _centro_privado(self):
        for rec in self:
            if rec.school_id.tipo_centro == 'Privado':
                rec.centro_privado = True
            else:
                rec.centro_privado = False

    @api.onchange('grupo_id')
    def onchange_grupo(self):
        if self.grupo_id.centro_gru_id.tipo_centro == 'Privado':
            self.centro_privado = True
        else:
            self.centro_privado = False

    @api.onchange('grupo_sisben')
    def _onchange_grupo_sisben(self):
        # nivel = self.env['nivel.sisben'].search([])
        # if len(nivel) == 0:
        #     for i in range(1, 21):
        #         self.env['nivel.sisben'].create({'name': i})

        if self.grupo_sisben == 'A':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'B':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'C':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8', '9', '10', '11', '12', '13', '14',
                                      '15', '16', '17', '18'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'D':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8', '9', '10', '11', '12', '13', '14',
                                      '15', '16', '17', '18', '19', '20', '21'])]
            return {'domain': {'numero_sisben': domain}}
        else:
            self.numero_sisben = False

    @api.depends('numero_sisben')
    def _compute_clasificacion_sisben(self):
        for rec in self:
            if rec.numero_sisben:
                if rec.grupo_sisben == 'A':
                    rec.nombre_cat_sisben = 'Pobreza extrema'
                elif rec.grupo_sisben == 'B':
                    rec.nombre_cat_sisben = 'Pobreza moderada'
                elif rec.grupo_sisben == 'C':
                    rec.nombre_cat_sisben = 'Vulnerable'
                elif rec.grupo_sisben == 'D':
                    rec.nombre_cat_sisben = 'No pobre, no vulnerable'
                else:
                    rec.nombre_cat_sisben = ''
            else:
                rec.nombre_cat_sisben = ''

class NovedadesRegistro(models.Model):
    _name = 'conectu_ninos.novedades'
    _description = 'Registro de novedades de Matricula'

    nino_noved_id = fields.Many2one('conectu_ninos.children', 'Contacto')
    novedad = fields.Selection([('Accidente', 'Accidente en el jardín'), ('Otro', 'Accidente en casa')], 'Tipo Novedad',
                               help='Clasificación de la novedad del niño')

    novedad_en_casa = fields.Selection([('Raspón','Raspón'), ('golpe','Golpe'), ('dolor','Dolor'), ('cortadura','Cortadura'), ('heridas','Heridas'), 
                    ('hematomas','Hematomas'), ('rasguños','Rasguños'), ('sangrado','Sangrado'), ('picaduras','Picaduras'), ('brotes','Brotes'), 
                    ('machucones','Machucones'), ('mordidas','Mordidas'), ('fracturas','Fracturas'), ('quemaduras','Quemaduras'), ('fiebre','Fiebre'), 
                    ('Otro','otro, ¿Cuál?') ], 'Detalle Tipo de Novedad',
                               help='Clasificación de la novedad en casa del niño')
    fecha_novedad = fields.Date(string='Fecha de Novedad')

    clasificacion = fields.Many2one("clasificaciones", string='Clasificación',
                                    help='Clasificación de la novedad del niño')
    text_otros = fields.Text('Otro ¿Cuál?')

    @api.onchange('novedad')
    def _onchange_novedad(self):
        if not self.novedad:
            domain = [('tipo', '=', False)]
        elif self.novedad == 'Ausencia':
            domain = ['|', ('tipo', '=', 'Ausencia'), ('tipo', '=', False)]
        elif self.novedad == 'Accidente':
            domain = ['|', ('tipo', '=', 'Accidente'), ('tipo', '=', False)]
        else:
            domain = [('tipo', '=', False)]

        return {'domain': {'clasificacion': domain}}


class Clasificacion(models.Model):
    _name = "clasificaciones"
    _description = "Tipo de clasificiaciones para cada tipo de novedad"
    _order = 'name'

    name = fields.Char('Clasficación')
    tipo = fields.Char('Tipo de novedad')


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
    _description = "Documentación de seguimiento del niño"

    nino_doc_id = fields.Many2one('conectu_ninos.children', 'Niño', help='Información Desarrollo del equipo',
                                  readonly=True)
    name = fields.Char(string='Título', help='Título del documento')
    fecha_documento = fields.Date(string='Fecha de Documento')
    documento_adjunto = fields.Binary(string='Archivo')
    filename = fields.Char('File name')


class Alertas(models.Model):
    _name = "conectu_ninos.alertas"
    _description = "Seguimiento Alertas del niño"

    nino_alerta_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Información alertas del niño',
                                     readonly=True)
    centro_id = fields.Many2one('conectu_centros.school', string="Centro del niño", readonly=True)
    grupo_id = fields.Many2one('conectu_centros.grupos', string="Grupo del niño", readonly=True)
    edad = fields.Char(string="Edad del niño", readonly=True)
    maestro1 = fields.Many2one('hr.employee', string="Maestro 1", readonly=True)
    maestro2 = fields.Many2one('hr.employee', string="Maestro 2", readonly=True)
    fecha_alerta = fields.Date(string='Fecha Alerta', help='Información de desarrollo del equipo del centro',)
    foto = fields.Binary(related="nino_alerta_id.foto", string="Foto", readonly=True)
    # dimension_alerta = fields.Selection([('Dimensión Cognitiva', 'Dimensión Cognitiva'),('Dimensión Corporal','Dimensión Corporal'),('Dimensión Socio-Afectiva','Dimensión Socio-Afectiva'),('Dimensión Comunicativa','Dimensión Comunicativa'),('Dimensión Creativa','Dimensión Creativa')],'Alerta en el Desarrollo',  help='Seleccione la dimensión asociada')
    alerta_cognitiva = fields.Boolean('Dimensión Cognitiva', help='Habilita los campos para madre gestante')
    alerta_corporal = fields.Boolean('Dimensión Corporal', help='Habilita los campos para madre gestante')
    alerta_comunicativa = fields.Boolean('Dimensión Comunicativa', help='Habilita los campos para madre gestante')
    alerta_socioafectiva = fields.Boolean('Dimensión Socio-Afectiva', help='Habilita los campos para madre gestante')
    alerta_creativa = fields.Boolean('Dimensión Creativa', help='Habilita los campos para madre gestante')

    nino_company_id = fields.Many2one(related="nino_alerta_id.school_id.company_id")
    profesional = fields.Many2one('hr.employee', 'Profesional Psicosocial', required=True,
                                  domain="[('psicosocial','=',True),('company_id', '=', nino_company_id)]",
                                  help='profesional Equipo Psicosocial')
    estado_alerta = fields.Selection([('Abierto', 'Abierta'), ('Cerrado', 'Cerrada')], 'Estado',
                                     help='Estado de la alerta', default='Abierto')
    descripcion = fields.Text(string='Descripción de la alerta')
    estrategia = fields.Text(string='Estrategias Apoyo Pedagógico')
    n_seguimientos = fields.Integer('N° de seguimientos realizados')
    n_inasistencia = fields.Integer('N° de inasistencias', compute='_compute_inasistencia')
    n_sesiones = fields.Integer('N° de sesiones realizadas')
    resumen = fields.Text('Resumen del proceso')
    evaluacion = fields.Text('Evaluación de los resultados')
    motivo = fields.Text('Motivo del cierre')
    fecha_cierre = fields.Date('Fecha cierre')
    creado = fields.Boolean('True cuando se guarda la alerta', default=False)
    quien_asistio = fields.Char('Nombre de la persona que asiste al cierre')
    parentesco_asistente = fields.Selection([('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'), ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco Asistente', help='Seleccione parentesco')

    @api.depends('fecha_cierre')
    def _compute_inasistencia(self):
        for rec in self:
            rec.n_inasistencia = 0
            if rec.fecha_alerta:
                mes = rec.fecha_alerta.month
                n_inasistencias = rec.env['asistencia.diaria'].search_count([('asistencia_id.mes', '=', str(mes)),
                                                                          ('nino_id', '=', rec.nino_alerta_id.id),
                                                                          ('presente', '=', False)])
                rec.n_inasistencia = n_inasistencias

    def cerrar_alerta(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cerrar alerta',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_cerrar_alerta_form_wizard').id,
            'res_model': 'cerrar.alerta',
            'context': {'default_fecha_cierre': fields.Date.today(), 'default_n_inasistencia': self.n_inasistencia, 'default_alerta_id' : self.id},
            'target': 'new'
        }

    @api.model
    def create(self, vals):
        if vals['estado_alerta'] == 'Abierto':
            fecha = vals['fecha_alerta']
            mes = datetime.datetime.strptime(fecha, '%Y-%m-%d').month
            año = datetime.datetime.strptime(fecha, '%Y-%m-%d').year
            alertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id'])])
            for alerta in alertas:
                if alerta.estado_alerta == 'Abierto':
                    if mes == alerta.fecha_alerta.month and año == alerta.fecha_alerta.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
                else:
                    if mes == alerta.fecha_cierre.month and año == alerta.fecha_cierre.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))

            vals['creado'] = True
            new_alerta = super(Alertas, self).create(vals)
        elif vals['estado_alerta'] == 'Cerrado':
            fecha = vals['fecha_cierre']
            mes = datetime.datetime.strptime(fecha, '%Y-%m-%d').month
            año = datetime.datetime.strptime(fecha, '%Y-%m-%d').year
            alertas_abiertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id']), ('fecha_cierre', '=', False)])
            if len(alertas_abiertas) == 0:
                raise ValidationError(_('No puede crear un cierre de alerta sin haber creado anteriormente una alerta'))
            alertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id'])])
            for alerta in alertas:
                if alerta.estado_alerta == 'Abierto':
                    if mes == alerta.fecha_alerta.month and año == alerta.fecha_alerta.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
                else:
                    if mes == alerta.fecha_cierre.month and año == alerta.fecha_cierre.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
            vals['creado'] = True
            new_alerta = super(Alertas, self).create(vals)
            for alerta in alertas:
                alerta.write({'fecha_cierre': new_alerta.fecha_cierre})

        return new_alerta


class Avances(models.Model):
    _name = "conectu_ninos.avances"
    _description = "Avance en el desarrollo del niño"

    nino_avan_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Informacion avances del niño',
                                   readonly=True)
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    centro_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', help='Centro asignado al niño', readonly=True)
    grupo_id = fields.Many2one("conectu_centros.grupos", string="Grupo asignado", readonly=True)
    nivel = fields.Selection([('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'),
                              ('Soñadores 4-6', 'Soñadores 4-6'), ('Soñadores 7-12', 'Soñadores 7-12'),
                              ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
                              ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')],
                             string='Tipo de informe', readonly=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', help='Maestro 1', store=True, readonly=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', help='Maestro 2', store=True, readonly=True)
    foto = fields.Binary(string="Foto", readonly=True, related="nino_avan_id.foto")
    edad = fields.Char(string="Edad", readonly=True)

    dim_cognitiva = fields.Text(string='Dimensión Cognitiva')
    dim_comunicativa = fields.Text(string='Dimensión Comunicativa')
    dim_socio_afectiva = fields.Text(string='Dimensión Socio-Afectiva')
    dim_corporal = fields.Text(string='Dimensión Corporal')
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
    _order = "fecha DESC"

    id_niño = fields.Many2one('conectu_ninos.children', 'Niño', required=True)
    estado_anterior = fields.Selection([('Matriculado', 'Matriculado'), ('Retirado', 'Retirado')], 'Estado anterior', )
    fecha = fields.Date('Fecha (matriculado, retiro, reingreso)')
    motivo_retiro = fields.Selection([('Grado', 'Grado'), ('Cambio de domicilio', 'Cambio de domicilio'),
                                      ('Traslado de institución', 'Traslado de institución'),
                                      ('Inasistencia recurrente', 'Inasistencia recurrente'),
                                      ('Retiro voluntario', 'Retiro voluntario'),
                                      ('Alto costo', 'Alto costo'), ('Enfermedad', 'Enfermedad'),
                                      ('Cambio de modalidad', 'Cambio de modalidad')], 'Motivo de retiro')
    cambio_estatus = fields.Many2one('cambio.estatus', 'Cambio de estatus')
    school_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard', domain="[('centro_gru_id', '=', school_id)]")
    formato_nivel = fields.Selection([('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Tipo de informe', required=True, store=True)
    maestro1 = fields.Many2one('hr.employee', string='Maestro 1', required=True, help='maestro Principal', store=True)
    maestro2 = fields.Many2one('hr.employee', string='Maestro 2', help='Maestro secundario', store=True)
    periodo = fields.Many2one('conectu_centros.periodos', string='Periodo', store=True, readonly=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Modalidad anterior', readonly=True, store=True, compute='_compute_group')
    periodo_new = fields.Many2one('conectu_centros.periodos', string='Periodo', store=True, readonly=True, compute='_compute_group')
    school_id_new = fields.Many2one('conectu_centros.school', 'Nuevo Centro aeioTU',
                                    help='School of the following standard')
    grupo_id_new = fields.Many2one('conectu_centros.grupos', 'Nuevo Grupo',
                                   help='School of the following standard',
                                   domain="[('centro_gru_id', '=', school_id_new)]")
    maestro1_new = fields.Many2one('hr.employee', string='Nuevo Maestro 1', help='Nuevo Maestro 1', readonly=True, store=True, compute='_compute_group')
    maestro2_new = fields.Many2one('hr.employee', string='Nuevo Maestro 2', help='Nuevo Maestro 2', readonly=True, store=True, compute='_compute_group')
    formato_nivel_new = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nuevo Tipo de informe', )
    edad_retiro = fields.Char('Edad  la que se retira')
    modalidad_new = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Nueva Modalidad', readonly=True, store=True, compute='_compute_group')
    estado_new = fields.Selection(
        [('Reingreso', 'Reingreso'), ('Retiro', 'Retiro'), ('Cambio', 'Cambio'), ('Matriculacion', 'Matriculado')],
        'Nuevo Estado', )

    @api.model
    def create(self, values):
        historial = super(Historial, self).create(values)
        if historial.estado_new == 'Retiro':
            historial.id_niño.estado = 'Retirado'
        elif historial.estado_new == 'Reingreso':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'maestro2': historial.maestro2_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'modalidad': historial.modalidad_new,
                 'periodo': historial.periodo_new})
        elif historial.estado_new == 'Cambio':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'maestro2': historial.maestro2_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'periodo': historial.periodo_new,
                 'modalidad': historial.modalidad_new})

        return historial

    @api.depends('grupo_id_new')
    def _compute_group(self):
        self.maestro1_new = self.grupo_id_new.maestro.id
        self.maestro2_new = self.grupo_id_new.maestro2.id
        self.modalidad_new = self.grupo_id_new.modalidad
        self.periodo_new = self.grupo_id_new.periodo_id.id


class ChecklistDocumentos(models.Model):
    _name = "conectu_ninos.checklist.documentos"
    _description = "Checklist de los documentos necesarios del niño"

    name = fields.Char('Documento de soporte')


class LineasDocumentos(models.Model):
    _name = "lineas.documentos"
    _description = "Líneas de los documentos agregados"

    documento_id = fields.Many2one('conectu_ninos.checklist.documentos', 'Documento')
    entregado = fields.Boolean('Entregado', default=True)
    niño_id = fields.Many2one('conectu_ninos.children', 'Niño relacionado')


class FamiliasAfectadas(models.Model):
    _name = "familias"
    _description = "N° de familias afectadas"

    centro_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', help='Centro', readonly=True)
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo', )
    n_matriculados = fields.Integer('N° de niños matriculados', compute='_compute_matriculados')
    n_familias = fields.Integer('N° de familias',)

    def _compute_matriculados(self):
        centros_habiles = self._context.get('allowed_company_ids', [])
        self.n_matriculados = self.env['conectu_ninos.children'].search([('school_id', 'in', centros_habiles),
                                                                         ('school_id.estado', '=', 'activo'),
                                                                         ('estado', '=', 'Matriculado'), ])


class NivelSisben(models.Model):
    _name = "nivel.sisben"
    _description = "Nivel de sisben"

    name = fields.Char('Numero')


class CambioEstatus(models.Model):
    _name = 'cambio.estatus'
    _description = 'Cambio de estatus del niño'

    name = fields.Char("Cambio de estaus")


class EncuentrosGrupalesInherit(models.Model):
    _inherit = "encuentros.grupales"

    asistencia_id = fields.Many2one('asistencia', string="Lista asistencia",
                                    domain=lambda x: [("school_id", "=", x.centro_id.id)])
    n_asistentes = fields.Integer('# de asistentes', compute='_copmute_n_ninos')

    @api.depends('grupo_id', 'asistencia_id')
    def _compute_n_ninos(self):
        for rec in self:
            rec.maestro1 = rec.grupo_id.maestro
            rec.maestro2 = rec.grupo_id.maestro2
            list_ninos = self.env['conectu_ninos.children'].read_group([('grupo_id', '=', rec.grupo_id.id),
                                                                        ('estado', '=', 'Matriculado')], fields=['nombre'],
                                                                       groupby=['nombre'])
            if rec.asistencia_id:
                rec.n_ninos = rec.asistencia_id.total_estudiantes
                rec.n_asistentes = rec.asistencia_id.total_presentes
            else:
                if len(list_ninos) > 0:
                    rec.n_ninos = len(list_ninos)
                    rec.n_asistentes = 0
                else:
                    rec.n_ninos = 0
                    rec.n_asistentes = 0
=======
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
import pandas as pd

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
    _rec_name = 'nombre_completo'

    # _order = "is_off_balance, code, company_id"
    # _check_company_auto = True

    @api.model
    def fields_get(self, fields=None):
        fields_to_hide = ['message_needaction', 'activity_ids', 'activity_exception_decoration', 'activity_state',
                          'activity_type_icon', 'message_attachment_count', 'message_follower_ids',
                          'message_channel_ids', 'message_partner_ids', 'activity_exception_icon', 'message_is_follower',
                          'message_main_attachment_id', 'message_has_error', 'message_ids', 'my_activity_date_deadline',
                          'activity_date_deadline', 'activity_summary', 'activity_type_id', 'message_needaction_counter',
                          'message_has_error_counter', 'done', 'activity_user_id', 'message_has_sms_error',
                          'message_unread', 'message_unread_counter', ]
        res = super(children, self).fields_get()
        for field in fields_to_hide:
            res[field]['exportable'] = False
        return res

    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('conectu_ninos', 'static/src/img', 'avatar.jpg')
        return base64.b64encode(open(image_path, 'rb').read())

    foto = fields.Binary('Foto', default=_default_image, help='Adjunte Fotografia')
    nombre = fields.Char(string='Nombres', required=True)
    apellido = fields.Char(string='Apellidos', required=True)
    apellido2 = fields.Char(string='Apellidos prueba texto', required=False, default="prueba")
    nombre_con_apellidos = fields.Char(string='campo computado prueba', compute='_compute_nombre_completo', store='True')
    nombre_completo = fields.Char('Nombre completo', compute="_compute_name")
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
    nacionalidad = fields.Many2one('res.country', string='Nacionalidad')
    country_id = fields.Many2one('res.country', string='Pais Nacimiento')
    state_id = fields.Many2one('res.country.state', string='Departamento')
    ciudad_nacimiento = fields.Many2one('res.city', string='Ciudad')
    edad_string = fields.Char(compute='_compute_student_age', string='Edad',
                              readonly=True, help='Enter student age')


    edad = fields.Integer(compute='_compute_student_age', string='Edad (Años)',
                          readonly=True, help='Enter student age')
    tipo_documento = fields.Selection([('Cédula de Ciudadania', 'Cédula'), ('Tarjeta Identidad', 'Tarjeta Identidad'),
                                       ('Cédula Extranjeria', 'Cédula Extranjeria'),
                                       ('Registro Civil', 'Registro Civil de nacimiento (NUIP)'),
                                       ('Identificación Extranjera', 'Identificación Extranjeria'),
                                       ('Pasaporte', 'Pasaporte'), ('Certificado Cabildo', 'Certificado Cabildo')],
                                      string='Tipo Documento')
    num_documento = fields.Float(string='N° Documento', group_operator=False)
    rh = fields.Selection(
        [('O+', 'O+'), ('O-', 'O-'), ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('AB+', 'AB+'),
         ('AB', 'AB')], string='Tipo de Sangre')

    observaciones = fields.Text(string='Observaciones')
    afiliacion_salud = fields.Boolean(string='Afiliado al Sistema de salud')
    tipo_afiliacion = fields.Selection(
        [('N.A.', 'No aplica'), ('Contributivo', 'Contributivo'), ('Subsidiado', 'Subsidiado')],
        string='Tipo de afiliación')
    entidad_salud = fields.Char(string='Nombre Entidad Salud - EPS')
    vacunas_covid = fields.Selection(
        [('Primera Dosis', 'Primera Dosis'), ('Esquema Completo ', 'Esquema Completo'), ('Sin Vacuna', 'Sin Vacuna')],
        string='Vacunación COVID')
    sexo = fields.Selection([('Masculino', 'Masculino'), ('Femenino', 'Femenino')], string='Sexo')
    es_restriccion_alimentaria = fields.Boolean(string='Restriccion Alimentaria')
    restriccion_alimentaria = fields.Char(string='¿Cuál?')
    soporte_restriccion_alimentaria = fields.Binary(string='Soporte')

    afectado_violencia = fields.Boolean('Afectado por la violencia(Desplazamiento)',
                                        help='El niño esta incluido en la poblacion afectada por la violencia')
    discapacidad = fields.Selection(
        [('Ninguna', 'Ninguna'), ('Cognitiva', 'Cognitiva'), ('Comunicativa', 'Comunicativa'),
         ('Socio afectiva', 'Socio afectiva'), ('Sensorial', 'Sensorial'), ('Multideficit', 'Multidéficit')],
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
         ('Kichwas', 'Kichwas'), ('Miscas', 'Miscas'), ('Otro', 'Otro')], string='Grupo indígena origen',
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
                                help='School of the following standard', domain=lambda self: [
            ('company_id', 'in', self._context.get('allowed_company_ids', []))])
    company_id = fields.Many2one('res.company', string="Centro", related='school_id.company_id')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard')
    maestro1 = fields.Many2one(related='grupo_id.maestro', string='Maestro 1', required=True, help='maestro Principal',
                               readonly=True)
    maestro2 = fields.Many2one(related='grupo_id.maestro2', string='Maestro 2', help='Maestro ', readonly=True)
    #Se cambia solo string de selection para temas solicitados por fula (08/2024)
    formato_nivel = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Informe periódico (0-3 meses)'), ('Soñadores 4-6', 'Informe periódico (4-6 meses)'),
         ('Soñadores 7-12', 'Informe periódico (7-12 meses)'), ('Caminadores', 'Informe periódico 1 a 2 años'), ('Exploradores', 'Informe periódico 2 a 3 años'),
         ('Aventureros', 'Informe periódico 3 a 4 años'), ('Investigadores', 'Informe periódico 4 a 5 años ')], string='Tipo de Informe', required=True)
    modalidad = fields.Selection(related='grupo_id.modalidad', string='Modalidad',
                                 readonly=True)
    periodo = fields.Many2one(related='grupo_id.periodo_id', string='Periodo')
    jardin_previo = fields.Selection([('Si', 'Si'), ('No', 'No')], string='¿Ha asistido a otro jardín?')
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
    vulnerabilidad_familia = fields.Many2many(        
        comodel_name='conectu_ninos.vulnerabilidad_familia', string='Perfil  vulnerabilidad familia:'
    )
    text_otros_is_visible = fields.Boolean(compute='_compute_visibility')

    conocimiento_jardin = fields.Selection([('red_social','Redes Sociales'),('familiar','Familiar'),('colaborador','Colaborador del Jardín'), ('evento','Evento del Jardín'), 
    ('otro,','Otro, ¿Cual?')],string='¿Cómo se enteró del jardín?')
    text_detalle_conocimiento = fields.Text('Detalle')
    
    perfil_familiar = fields.Selection(
        [('No Aplica', 'Ninguno'), ('Madre cabeza de Familia', 'Madre/Padre cabeza de familia  '),
         ('Situación de Desplazamiento', 'Situación o víctima de desplazamiento forzado'), ('Conflicto Armado', 'Víctima de Conflicto armado  '),
         ('Reinsertado', 'Reinsertado'), ('Desempleado', 'Cuidadores en situación de Desempleo '), ('Enfermedad', 'Cabeza de hogar sufre de alguna enfermedad'),
         ('Analfabetismo', 'Cuidadores con analfabetismo'), ('Desnutricion', 'Cuidadores con Desnutrición'), ('Adicciones', 'Cuidadores con Adicciones'),
         ('Inasistencia Alimentaria', 'Inasistencia Alimentaria'), ('Carencia de Vivienda', 'Carencia de Vivienda'),
         ('Población Migrante', 'Población Migrante'), ('Afectados Ola invernal', 'Afectados Ola invernal'),('violencia intrafamiliar', 'Posible o confirmada violencia intrafamiliar '),
         ('Discapacidad','Situación de discapacidad de uno de los cuidadores'), ('Habilidad calle','Cuidadores con habitabilidad en calle'),
         ('Zona de tolerancia','Cuidadores con habitabilidad en zonas de tolerancia'),('sancion judicial','Cuidadores con sanción judicial'),('Otro', 'Otro')], string='Perfil  vulnerabilidad familia:')
    #Campo de texto para cuando se seleccione Otro
    text_otros_perfil_fam = fields.Text('Otro ¿Cuál?')
    estrato = fields.Selection([('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6')],
                               string='Estrato Socioeconómico')
    categ_sisben = fields.Selection([('SI', 'SI'), ('NO', 'NO')], string='¿Tiene Sisben?')

    # informacion de familias
    nhermanos = fields.Integer('Número de hermanos', compute="_compute_hermanos")
    nombre_fam1 = fields.Char(string='Nombre Familiar 1')
    parentesco_fam1 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco Familiar 1', help='Seleccione parentesco')
    tdocumento_fam1 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento familiar 1')
    numdocumento_fam1 = fields.Float('Documento Identidad familiar 1', help='Documento Identidad familiar 1')
    fnacimiento_fam1 = fields.Date("Fecha Nacimiento familiar 1", help='Fecha de ingreso del familiar 1')
    edad_fam1 = fields.Integer(compute='_compute_family_age', string='Edad familiar 1', help='Edad del familiar 1', stored=True)
    nacionalidad_fam1 = fields.Many2one('res.country', string='Nacionalidad familiar 1')
    direccion_fam1 = fields.Char(string='Dirección familiar 1')
    telefono_fam1 = fields.Char(string='Teléfono familiar 1')
    nivelestudio_fam1 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio familiar 1',
        help='Seleccion el nivel de estudios del contacto')
    correo_fam1 = fields.Char('Correo familiar(1)')
    estadocivil_fam1 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil familiar 1', help='Seleccion el estado civil')
    autoriza_fotografias = fields.Selection([('si', 'Si'), ('no', 'No')], string='¿Autoriza la toma fotográfica y de video?')

    nombre_fam2 = fields.Char(string='Nombre Familiar 2')
    parentesco_fam2 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco familiar 2', help='Seleccione parentesco')
    tdocumento_fam2 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento familiar 2')
    numdocumento_fam2 = fields.Float("Documento familiar 2", help='Documento Identidad familiar 2',)
    fnacimiento_fam2 = fields.Date("Fecha Nacimiento familiar 2", help='Fecha de ingreso del familiar 2')
    edad_fam2 = fields.Integer(compute='_compute_family_age2', string='Edad familiar 2', help='Edad del familiar 2', stored=True)
    nacionalidad_fam2 = fields.Many2one('res.country', string='Nacionalidad familiar 2')
    direccion_fam2 = fields.Char(string='Dirección familiar 2')
    telefono_fam2 = fields.Char(string='Teléfono familiar 2')
    nivelestudio_fam2 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio familiar 2',
        help='Seleccion el nivel de estudios del familiar 2')
    estadocivil_fam2 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil familiar 2', help='Seleccion el estado civil')
    correo_fam2 = fields.Char('Correo familiar(2)')

    # contacto de emergencia
    nombre_fam3 = fields.Char(string='Nombre Contacto emergencia')
    parentesco_fam3 = fields.Selection(
        [('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'),
         ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco (cont. emergencia)', help='Seleccione parentesco')
    tdocumento_fam3 = fields.Selection(
        [('Cédula de Ciudadania', 'Cédula'), ('Cédula Extranjeria', 'Cédula Extranjeria'),
         ('tarjeta de identidad', 'Tarjeta de identidad'),
         ('Identificación Extranjera', 'Identificación Extranjeria'), ('Pasaporte', 'Pasaporte'),
         ('Certificado Cabildo', 'Certificado Cabildo')], string='Tipo Documento cont. emergencia')
    numdocumento_fam3 = fields.Float("Documento Identidad cont. emergencia", help='Documento Identidad cont. emergencia')
    fnacimiento_fam3 = fields.Date("Fecha Nacimiento cont. emergencia", help='Fecha de ingreso del cont. emergencia')
    edad_fam3 = fields.Integer(compute='_compute_family_age3', string='Edad cont. emergencia', help='Edad del contacto', stored=True)
    nacionalidad_fam3 = fields.Many2one('res.country', string='Nacionalidad cont. emergencia')
    direccion_fam3 = fields.Char(string='Dirección cont. emergencia')
    telefono_fam3 = fields.Char(string='Teléfono cont. emergencia')
    nivelestudio_fam3 = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnológico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio cont. emergencia',
        help='Seleccion el nivel de estudios del contacto')
    estadocivil_fam3 = fields.Selection(
        [('Soltero', 'Soltero'), ('Casado', 'Casado'), ('Unión libre', 'Unión libre'), ('Divorciado', 'Divorciado'),
         ('Viudo', 'Viudo')], 'Estado Civil cont. emergencia', help='Seleccion el estado civil')
    correo_fam3 = fields.Char('Correo familiar(3)')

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
    school_old = fields.Char('¿De Cuál centro viene?')
    cuanto_duro = fields.Integer('¿Cuánto tiempo duro? (Meses)')

    # campos comité
    madre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Madre:')
    padre_comite = fields.Selection([('Si', 'Si'), ('No', 'No')], 'Padre:')
    tipo_comite = fields.Char('Tipo de comité')
    estado_nutricional = fields.One2many("estado.nutricional", "nino_id")
    centro_privado = fields.Boolean("Centro privado", compute='_centro_privado')
    jornada = fields.Selection(selection=[('media', 'Media Jornada (7:30am - 12pm)'), ('completa', 'Jornada Completa (7:30am - 3pm)'),
                                          ('extendida', 'Jornada Extendida (7:30am - 5pm)')], string="Jornada")
    tarifa_mensual = fields.Float('Tarifa mensual')
    referido = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Referido")
    almuerzo = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Almuerzo diario")
    desayuno = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Desayuno diario")
    extracurricular = fields.Selection(selection=[('SI', 'SI'), ('NO', 'NO')], string="Extracurriculares")
    tipo_extracurricular = fields.Char("Tipo de extracurricular")
    responsable_pago = fields.Char("Responsable Pago")
    codigo_responsable = fields.Char("Codigo Responsable")
    grupo_sisben = fields.Selection(selection=[('A', 'A'), ('B', 'B'),
                                               ('C', 'C'), ('D', 'D')],
                                    string="Categoría del sisben")
    numero_sisben = fields.Many2one('nivel.sisben', string="Nivel de sisben")
    nombre_cat_sisben = fields.Char('Nombre categoría del sisben', compute='_compute_clasificacion_sisben')
    archivo = fields.Binary("Archivo de cargue masivo")
    nombre_archivo = fields.Char("Nombre del archivo")

    register_history_line_ids = fields.One2many('conectu_ninos.register.history.line', 'children_id', string='Historial de registros')

    #Costos
    tarifa_detalle_anio_ids = fields.One2many('children.tarifa', 'children_id', string='Detalles de la Tarifa Anual', domain=[('tipo_tarifa', '=', 'anual')], context={'default_tipo_tarifa': 'anual'})

    tarifa_detalle__mes_ids = fields.One2many('children.tarifa', 'children_id', string='Detalles de la Tarifa Mesual',domain=[('tipo_tarifa', '=', 'mensual')], context={'default_tipo_tarifa': 'mensual'})



    @api.depends('vulnerabilidad_familia')
    def _compute_visibility(self):
        for rec in self:
            rec.text_otros_is_visible = 'Otro' in rec.vulnerabilidad_familia.mapped('name')

    def apply(self):
        if self.archivo:
            if str(self.nombre_archivo).endswith(('xlsx', 'xlsm', 'xlsb', 'xltx', 'csv', 'XLSX', 'CSV')):
                try:
                    f = base64.decodestring(self.archivo)
                    dataframe2 = pd.read_excel(f, sheet_name=None, names=['codigo_centro', 'apellidos', 'nombres',
                                                                          'documento', 'fecha', 'peso',
                                                                          'talla', 'resultado'])
                    lineas_leidas = []
                    lineas_no_leidas = []
                    for key in dataframe2:
                        for index in dataframe2[key].index:
                            documento = dataframe2[key]['documento'][index]
                            id_centro = int(dataframe2[key]['codigo_centro'][index])
                            nino_id = self.env["conectu_ninos.children"].search([('num_documento', 'ilike', documento),
                                                                                 ('school_id', '=', id_centro)])
                            if nino_id:
                                vals = []
                                vals.append({'nino_id': nino_id.id,
                                             'fecha': dataframe2[key]['fecha'][index],
                                             'peso': dataframe2[key]['peso'][index],
                                             'talla': dataframe2[key]['talla'][index],
                                             'resultado': dataframe2[key]['resultado'][index]})
                                self.env["estado.nutricional"].create(vals)
                                lineas_leidas.append(index)
                            else:
                                lineas_no_leidas.append(index)
                except (ValueError, ValidationError) as e:
                    if str(e) == 'Number of passed names did not match number of header fields in the file':
                        raise ValidationError("El numero de columnas del archivo no concuerda con las"
                                              " columnas esperadas")
                    else:
                        raise ValidationError("No se pudo leer el archivo")
        else:
            raise ValidationError("Debe cargar un archivo")
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'message': _("Se guardo con éxito."),
            }
        }

    @api.model
    def default_get(self, fields_list):
        res = super(children, self).default_get(fields_list)
        documentos = self.env["conectu_ninos.checklist.documentos"].search([])
        vals = []
        for documento in documentos:
            vals.append((0, 0, {'documento_id': documento}))
        res.update({'checklist_documentos_ids': vals})

        return res

    checklist_documentos_ids = fields.One2many('lineas.documentos', 'niño_id', string='Checklist Documentos')

    # def name_get(self):
    #     result = []
    #     for rec in self:
    #         result.append((rec.id, rec.nombre + ' ' + rec.apellido))
    #         return result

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
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad = 0
            rec.edad_string = '0'
            fecha_nacimiento = rec.nacimiento_fecha
            if rec.nacimiento_fecha and rec.nacimiento_fecha < current_dt:
                edad = current_dt - fecha_nacimiento
                rec.edad = edad.days / 365
                rec.edad_string = rec.calcularEdad(current_dt)

    def _compute_nombre_completo(self):
        for rec in self:
            apellido2 = rec.apellido2 if rec.apellido2 else ''
            rec.nombre_con_apellidos = rec.nombre + ' ' + rec.apellido + ' ' + apellido2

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

    @api.depends('fnacimiento_fam3')
    def _compute_family_age3(self):
        '''Method to calculate student age'''
        current_dt = fields.Date.today()
        for rec in self:
            rec.edad_fam3 = 0
            if rec.fnacimiento_fam3 and rec.fnacimiento_fam3 < current_dt:
                start = rec.fnacimiento_fam3
                age_calc = ((current_dt - start).days / 365)
                # Age should be greater than 0
                if age_calc > 0.0:
                    rec.edad_fam3 = age_calc

    # DEFINE COMPOARTAMIENTO SMART BUTTONS BOTONES
    def get_documentacion(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Documentación',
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
            'context': {'default_nino_alerta_id': self.id, 'default_centro_id': self.school_id.id, 'default_grupo_id': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id, 'default_edad': self.edad_string},
            'target': 'current'
        }

    def get_avances(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Avances en el Aprendizaje',
            'view_mode': 'tree,form',
            'res_model': 'conectu_ninos.avances',
            'domain': [('nino_avan_id', '=', self.id)],
            'context': {'default_nino_avan_id': self.id, 'default_centro_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id, 'default_nivel': self.formato_nivel,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_edad': self.edad_string},
            'target': 'current'
        }

    # DEFINITION DE BOTONES DE SEGUIMIENTO
    def get_seguimientos_sonador0(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 0-3)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores0',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_0_search').id, 'search'],
        }

    def get_seguimientos_sonador4(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 4-6)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores4',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_4_search').id, 'search'],
        }

    def get_seguimientos_sonador7(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Soñadores 7-12)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_sonadores7',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_sonadores_7_search').id, 'search'],
        }

    def get_seguimientos_exploradores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Exploradores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_exploradores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_exploradores_search').id, 'search'],
        }

    def get_seguimientos_caminadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Caminadores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_caminadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_caminadores_search').id, 'search'],
        }

    def get_seguimientos_aventureros(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Aventureros)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_aventureros',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_aventureros_search').id, 'search'],
        }

    def get_seguimientos_investigadores(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informes del Desarrollo y Aprendizaje (Investigadores)',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_investigadores',
            'domain': [('nino_seg_id', '=', self.id)],
            'context': {'default_nino_seg_id': self.id, 'default_nombre_nino': self.nombre_completo,
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_investigadores_search').id, 'search'],
        }

    def get_seguimientos_madres(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Informe mensual madre gestante',
            'view_mode': 'tree,form,graph',
            'res_model': 'conectu_ninos.seg_madres',
            'domain': [('madre_seg_id', '=', self.id)],
            'context': {'default_madre_seg_id': self.id, 'default_fecha_seguimiento': fields.Date.today(),
                        'default_edad': self.edad_string, 'default_centro': self.school_id.id, 'default_grupo': self.grupo_id.id,
                        'default_maestro1': self.maestro1.id, 'default_maestro2': self.maestro2.id,
                        'default_fecha_ingreso': self.ingreso_fecha},
            'target': 'current',
            'search_view_id': [self.env.ref('conectu_ninos.view_seg_madres_search').id, 'search'],
        }

    def retirar(self):
        self.ensure_one()
        fecha_actual = fields.Date.today()
        edad = self.calcularEdad(fecha_actual)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Retiro',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_retiro_form').id,
            'res_model': 'conectu_ninos.historial',
            'context': {'default_id_niño': self.id, 'default_school_id': self.school_id.id,
                        'default_grupo_id': self.grupo_id.id, 'default_estado_new': 'Retiro',
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_maestro2': self.maestro2.id,
                        'default_periodo': self.periodo.id,
                        'default_modalidad': self.modalidad,
                        'default_fecha': fields.Date.today(), 'default_edad_retiro': str(edad)},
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
                        'default_periodo': self.periodo.id,
                        'default_modalidad': self.modalidad,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_maestro2': self.maestro2.id,
                        'default_estado_new': 'Reingreso',
                        'default_fecha': fields.Date.today()},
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
                        'default_periodo': self.periodo.id, 'default_modalidad': self.modalidad,
                        'default_formato_nivel': self.formato_nivel, 'default_maestro1': self.maestro1.id,
                        'default_estado_new': 'Cambio', 'default_maestro2': self.maestro2.id,
                        'default_fecha': fields.Date.today()},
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
            'target': 'current',
            'view_id': self.env.ref('conectu_ninos.view_historial_all_tree').id,
        }

    def write(self, values):
        return super(children, self).write(values)

    @api.model
    def create(self, values):
        if values.get('tipo_documento'):
            existe = self.env['conectu_ninos.children'].search_count([('tipo_documento', '=', values.get('tipo_documento')),
                                                                      ('num_documento', '=', values.get('num_documento'))])

            if existe > 0:
                raise ValidationError(_("El niño o madre gestante ya existe en el sistema."))
        new_children = super(children, self).create(values)
        new_children.creado = True
        self.env["conectu_ninos.historial"].search([('id', '=', new_children.id)]).create(
            {'id_niño': new_children.id, 'estado_new': 'Matriculacion', 'school_id': new_children.school_id.id,
             'grupo_id': new_children.grupo_id.id, 'maestro1': new_children.maestro1.id,
             'formato_nivel': new_children.formato_nivel, 'fecha': new_children.ingreso_fecha,
             'modalidad': new_children.modalidad, 'maestro2': new_children.maestro2.id,
             'periodo': new_children.periodo.id})

        return new_children

    def calcularEdad(self, fecha):
        fecha_nacimiento = self.nacimiento_fecha
        edad_dif = relativedelta(fecha, fecha_nacimiento)
        edad = str(edad_dif.years) + " Años y " + str(edad_dif.months) + " Meses"  # str(int(meses * 10)) + " Meses"
        return edad

    def _compute_n_historial(self):
        for rec in self:
            count = self.env['conectu_ninos.historial'].search_count([('id_niño', '=', rec.id)])
            rec.historial = count

    @api.onchange('school_id')
    def _onchange_school_id(self):
        list_grupos = self.env.user.grupo_id.ids
        list_string = ",".join(map(str, list_grupos))
        dominio_grupo = "[('centro_gru_id', '=', " + str(self.school_id.id) + "), ('estado', '=', 'activo'), ('id', 'in', [" + list_string + "])]"
        return {'domain': {'grupo_id': dominio_grupo}}

    @api.depends('nombre', 'apellido')
    def _compute_name(self):
        for rec in self:
            rec.nombre_completo = '%s %s' % (rec.nombre, rec.apellido)

    @api.depends('parentesco_fam1', 'parentesco_fam2')
    def _compute_hermanos(self):
        parentesco_fam1 = self.parentesco_fam1
        parentesco_fam2 = self.parentesco_fam2
        ndoc_fam1 = self.numdocumento_fam1
        ndoc_fam2 = self.numdocumento_fam2
        self.nhermanos = 0
        # if parentesco_fam1 == 'Madre' or parentesco_fam2 == 'Madre' or parentesco_fam1 == 'Padre' or parentesco_fam2 == 'Padre':
        #     if ndoc_fam1 != 0 and ndoc_fam2 != 0:
        #         hermanos = self.env['conectu_ninos.children'].read_group([
        #             '|', '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam1', '=', ndoc_fam2),
        #             '|', ('numdocumento_fam2', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam2),
        #             ('id', '!=', self.id if type(self.id) == int else self.id.origin)], fields=['nombre'],
        #             groupby=['nombre'])
        #         self.nhermanos = len(hermanos)
        #     else:
        #         if ndoc_fam1 != 0:
        #             hermanos = self.env['conectu_ninos.children'].read_group([
        #                 '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
        #                 ('id', '!=', self.id if type(self.id) == int else self.id.origin)],
        #                 fields=['nombre'],
        #                 groupby=['nombre'])
        #             self.nhermanos = len(hermanos)
        #         elif ndoc_fam2 != 0:
        #             hermanos = self.env['conectu_ninos.children'].read_group([
        #                 '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
        #                 ('id', '!=', self.id if type(self.id) == int else self.id.origin)],
        #                 fields=['nombre'],
        #                 groupby=['nombre'])
        #             self.nhermanos = len(hermanos)
        self.nhermanos = len(self.buscarHermanos(self))

    def buscarHermanos(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Madre' or parentesco_fam2 == 'Madre' or parentesco_fam1 == 'Padre' or parentesco_fam2 == 'Padre':
            if ndoc_fam1 != 0 and ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam1', '=', ndoc_fam2),
                    '|', ('numdocumento_fam2', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
            else:
                if ndoc_fam1 != 0:
                    hermanos = self.env['conectu_ninos.children'].search([
                        '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                        ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

                elif ndoc_fam2 != 0:
                    hermanos = self.env['conectu_ninos.children'].search([
                        '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                        ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def buscarHermanosPadre(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Padre':
            if ndoc_fam1 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
        elif parentesco_fam2 == 'Padre':
            if ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def buscarHermanosMadre(self, niño):
        parentesco_fam1 = niño.parentesco_fam1
        parentesco_fam2 = niño.parentesco_fam2
        ndoc_fam1 = niño.numdocumento_fam1
        ndoc_fam2 = niño.numdocumento_fam2
        hermanos = {}

        if parentesco_fam1 == 'Madre':
            if ndoc_fam1 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam1), ('numdocumento_fam2', '=', ndoc_fam1),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])
        elif parentesco_fam2 == 'Madre':
            if ndoc_fam2 != 0:
                hermanos = self.env['conectu_ninos.children'].search([
                    '|', ('numdocumento_fam1', '=', ndoc_fam2), ('numdocumento_fam2', '=', ndoc_fam2),
                    ('id', '!=', niño.id if type(niño.id) == int else niño.id.origin)])

        return hermanos

    def _centro_privado(self):
        for rec in self:
            if rec.school_id.tipo_centro == 'Privado':
                rec.centro_privado = True
            else:
                rec.centro_privado = False

    @api.onchange('grupo_id')
    def onchange_grupo(self):
        if self.grupo_id.centro_gru_id.tipo_centro == 'Privado':
            self.centro_privado = True
        else:
            self.centro_privado = False

    @api.onchange('grupo_sisben')
    def _onchange_grupo_sisben(self):
        # nivel = self.env['nivel.sisben'].search([])
        # if len(nivel) == 0:
        #     for i in range(1, 21):
        #         self.env['nivel.sisben'].create({'name': i})

        if self.grupo_sisben == 'A':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'B':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'C':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8', '9', '10', '11', '12', '13', '14',
                                      '15', '16', '17', '18'])]
            return {'domain': {'numero_sisben': domain}}
        elif self.grupo_sisben == 'D':
            self.numero_sisben = False
            domain = [('name', 'in', ['1', '2', '3', '4', '5', '6', '8', '9', '10', '11', '12', '13', '14',
                                      '15', '16', '17', '18', '19', '20', '21'])]
            return {'domain': {'numero_sisben': domain}}
        else:
            self.numero_sisben = False

    @api.depends('numero_sisben')
    def _compute_clasificacion_sisben(self):
        for rec in self:
            if rec.numero_sisben:
                if rec.grupo_sisben == 'A':
                    rec.nombre_cat_sisben = 'Pobreza extrema'
                elif rec.grupo_sisben == 'B':
                    rec.nombre_cat_sisben = 'Pobreza moderada'
                elif rec.grupo_sisben == 'C':
                    rec.nombre_cat_sisben = 'Vulnerable'
                elif rec.grupo_sisben == 'D':
                    rec.nombre_cat_sisben = 'No pobre, no vulnerable'
                else:
                    rec.nombre_cat_sisben = ''
            else:
                rec.nombre_cat_sisben = ''

class NovedadesRegistro(models.Model):
    _name = 'conectu_ninos.novedades'
    _description = 'Registro de novedades de Matricula'

    nino_noved_id = fields.Many2one('conectu_ninos.children', 'Contacto')
    novedad = fields.Selection([('Accidente', 'Accidente en el jardín'), ('Otro', 'Accidente en casa')], 'Tipo Novedad',
                               help='Clasificación de la novedad del niño')

    novedad_en_casa = fields.Selection([('Raspón','Raspón'), ('golpe','Golpe'), ('dolor','Dolor'), ('cortadura','Cortadura'), ('heridas','Heridas'), 
                    ('hematomas','Hematomas'), ('rasguños','Rasguños'), ('sangrado','Sangrado'), ('picaduras','Picaduras'), ('brotes','Brotes'), 
                    ('machucones','Machucones'), ('mordidas','Mordidas'), ('fracturas','Fracturas'), ('quemaduras','Quemaduras'), ('fiebre','Fiebre'), 
                    ('Otro','otro, ¿Cuál?') ], 'Detalle Tipo de Novedad',
                               help='Clasificación de la novedad en casa del niño')
    fecha_novedad = fields.Date(string='Fecha de Novedad')

    clasificacion = fields.Many2one("clasificaciones", string='Clasificación',
                                    help='Clasificación de la novedad del niño')
    text_otros = fields.Text('Otro ¿Cuál?')

    @api.onchange('novedad')
    def _onchange_novedad(self):
        if not self.novedad:
            domain = [('tipo', '=', False)]
        elif self.novedad == 'Ausencia':
            domain = ['|', ('tipo', '=', 'Ausencia'), ('tipo', '=', False)]
        elif self.novedad == 'Accidente':
            domain = ['|', ('tipo', '=', 'Accidente'), ('tipo', '=', False)]
        else:
            domain = [('tipo', '=', False)]

        return {'domain': {'clasificacion': domain}}


class Clasificacion(models.Model):
    _name = "clasificaciones"
    _description = "Tipo de clasificiaciones para cada tipo de novedad"
    _order = 'name'

    name = fields.Char('Clasficación')
    tipo = fields.Char('Tipo de novedad')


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
    _description = "Documentación de seguimiento del niño"

    nino_doc_id = fields.Many2one('conectu_ninos.children', 'Niño', help='Información Desarrollo del equipo',
                                  readonly=True)
    name = fields.Char(string='Título', help='Título del documento')
    fecha_documento = fields.Date(string='Fecha de Documento')
    documento_adjunto = fields.Binary(string='Archivo')
    filename = fields.Char('File name')


class Alertas(models.Model):
    _name = "conectu_ninos.alertas"
    _description = "Seguimiento Alertas del niño"

    nino_alerta_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Información alertas del niño',
                                     readonly=True)
    centro_id = fields.Many2one('conectu_centros.school', string="Centro del niño", readonly=True)
    grupo_id = fields.Many2one('conectu_centros.grupos', string="Grupo del niño", readonly=True)
    edad = fields.Char(string="Edad del niño", readonly=True)
    maestro1 = fields.Many2one('hr.employee', string="Maestro 1", readonly=True)
    maestro2 = fields.Many2one('hr.employee', string="Maestro 2", readonly=True)
    fecha_alerta = fields.Date(string='Fecha Alerta', help='Información de desarrollo del equipo del centro',)
    foto = fields.Binary(related="nino_alerta_id.foto", string="Foto", readonly=True)
    # dimension_alerta = fields.Selection([('Dimensión Cognitiva', 'Dimensión Cognitiva'),('Dimensión Corporal','Dimensión Corporal'),('Dimensión Socio-Afectiva','Dimensión Socio-Afectiva'),('Dimensión Comunicativa','Dimensión Comunicativa'),('Dimensión Creativa','Dimensión Creativa')],'Alerta en el Desarrollo',  help='Seleccione la dimensión asociada')
    alerta_cognitiva = fields.Boolean('Dimensión Cognitiva', help='Habilita los campos para madre gestante')
    alerta_corporal = fields.Boolean('Dimensión Corporal', help='Habilita los campos para madre gestante')
    alerta_comunicativa = fields.Boolean('Dimensión Comunicativa', help='Habilita los campos para madre gestante')
    alerta_socioafectiva = fields.Boolean('Dimensión Socio-Afectiva', help='Habilita los campos para madre gestante')
    alerta_creativa = fields.Boolean('Dimensión Creativa', help='Habilita los campos para madre gestante')

    nino_company_id = fields.Many2one(related="nino_alerta_id.school_id.company_id")
    profesional = fields.Many2one('hr.employee', 'Profesional Psicosocial', required=True,
                                  domain="[('psicosocial','=',True),('company_id', '=', nino_company_id)]",
                                  help='profesional Equipo Psicosocial')
    estado_alerta = fields.Selection([('Abierto', 'Abierta'), ('Cerrado', 'Cerrada')], 'Estado',
                                     help='Estado de la alerta', default='Abierto')
    descripcion = fields.Text(string='Descripción de la alerta')
    estrategia = fields.Text(string='Estrategias Apoyo Pedagógico')
    n_seguimientos = fields.Integer('N° de seguimientos realizados')
    n_inasistencia = fields.Integer('N° de inasistencias', compute='_compute_inasistencia')
    n_sesiones = fields.Integer('N° de sesiones realizadas')
    resumen = fields.Text('Resumen del proceso')
    evaluacion = fields.Text('Evaluación de los resultados')
    motivo = fields.Text('Motivo del cierre')
    fecha_cierre = fields.Date('Fecha cierre')
    creado = fields.Boolean('True cuando se guarda la alerta', default=False)
    quien_asistio = fields.Char('Nombre de la persona que asiste al cierre')
    parentesco_asistente = fields.Selection([('Madre', 'Madre'), ('Padre', 'Padre'), ('Tío', 'Tío (a)'), ('Abuelo', 'Abuelo (a)'),
         ('Hermano', 'Hermano (a)'), ('Acudiente', 'Acudiente'), ('Esposo', 'Esposo (a)'), ('Compañero unión libre', 'Compañero unión libre'),
         ('Otro Familiar', 'Otro Familiar')], 'Parentesco Asistente', help='Seleccione parentesco')

    @api.depends('fecha_cierre')
    def _compute_inasistencia(self):
        for rec in self:
            rec.n_inasistencia = 0
            if rec.fecha_alerta:
                mes = rec.fecha_alerta.month
                n_inasistencias = rec.env['asistencia.diaria'].search_count([('asistencia_id.mes', '=', str(mes)),
                                                                          ('nino_id', '=', rec.nino_alerta_id.id),
                                                                          ('presente', '=', False)])
                rec.n_inasistencia = n_inasistencias

    def cerrar_alerta(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cerrar alerta',
            'view_mode': 'form',
            'view_id': self.env.ref('conectu_ninos.view_cerrar_alerta_form_wizard').id,
            'res_model': 'cerrar.alerta',
            'context': {'default_fecha_cierre': fields.Date.today(), 'default_n_inasistencia': self.n_inasistencia, 'default_alerta_id' : self.id},
            'target': 'new'
        }

    @api.model
    def create(self, vals):
        if vals['estado_alerta'] == 'Abierto':
            fecha = vals['fecha_alerta']
            mes = datetime.datetime.strptime(fecha, '%Y-%m-%d').month
            año = datetime.datetime.strptime(fecha, '%Y-%m-%d').year
            alertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id'])])
            for alerta in alertas:
                if alerta.estado_alerta == 'Abierto':
                    if mes == alerta.fecha_alerta.month and año == alerta.fecha_alerta.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
                else:
                    if mes == alerta.fecha_cierre.month and año == alerta.fecha_cierre.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))

            vals['creado'] = True
            new_alerta = super(Alertas, self).create(vals)
        elif vals['estado_alerta'] == 'Cerrado':
            fecha = vals['fecha_cierre']
            mes = datetime.datetime.strptime(fecha, '%Y-%m-%d').month
            año = datetime.datetime.strptime(fecha, '%Y-%m-%d').year
            alertas_abiertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id']), ('fecha_cierre', '=', False)])
            if len(alertas_abiertas) == 0:
                raise ValidationError(_('No puede crear un cierre de alerta sin haber creado anteriormente una alerta'))
            alertas = self.env['conectu_ninos.alertas'].search(
                [('nino_alerta_id', '=', self.env.context['default_nino_alerta_id'])])
            for alerta in alertas:
                if alerta.estado_alerta == 'Abierto':
                    if mes == alerta.fecha_alerta.month and año == alerta.fecha_alerta.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
                else:
                    if mes == alerta.fecha_cierre.month and año == alerta.fecha_cierre.year:
                        raise ValidationError(_('Solo puede crear o una alerta o un cierre de alerta por mes'))
            vals['creado'] = True
            new_alerta = super(Alertas, self).create(vals)
            for alerta in alertas:
                alerta.write({'fecha_cierre': new_alerta.fecha_cierre})

        return new_alerta


class Avances(models.Model):
    _name = "conectu_ninos.avances"
    _description = "Avance en el desarrollo del niño"

    nino_avan_id = fields.Many2one('conectu_ninos.children', 'Niño Asociado', help='Informacion avances del niño',
                                   readonly=True)
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes cuando se identificó la alerta ')
    centro_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', help='Centro asignado al niño', readonly=True)
    grupo_id = fields.Many2one("conectu_centros.grupos", string="Grupo asignado", readonly=True)
    nivel = fields.Selection([('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'),
                              ('Soñadores 4-6', 'Soñadores 4-6'), ('Soñadores 7-12', 'Soñadores 7-12'),
                              ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
                              ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')],
                             string='Tipo de informe', readonly=True)
    maestro1 = fields.Many2one('hr.employee', 'Maestro 1', help='Maestro 1', store=True, readonly=True)
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2', help='Maestro 2', store=True, readonly=True)
    foto = fields.Binary(string="Foto", readonly=True, related="nino_avan_id.foto")
    edad = fields.Char(string="Edad", readonly=True)

    dim_cognitiva = fields.Text(string='Dimensión Cognitiva')
    dim_comunicativa = fields.Text(string='Dimensión Comunicativa')
    dim_socio_afectiva = fields.Text(string='Dimensión Socio-Afectiva')
    dim_corporal = fields.Text(string='Dimensión Corporal')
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
    _order = "fecha DESC"

    id_niño = fields.Many2one('conectu_ninos.children', 'Niño', required=True)
    estado_anterior = fields.Selection([('Matriculado', 'Matriculado'), ('Retirado', 'Retirado')], 'Estado anterior', )
    fecha = fields.Date('Fecha (matriculado, retiro, reingreso)')
    motivo_retiro = fields.Selection([('Grado', 'Grado'), ('Cambio de domicilio', 'Cambio de domicilio'),
                                      ('Traslado de institución', 'Traslado de institución'),
                                      ('Inasistencia recurrente', 'Inasistencia recurrente'),
                                      ('Retiro voluntario', 'Retiro voluntario'),
                                      ('Alto costo', 'Alto costo'), ('Enfermedad', 'Enfermedad'),
                                      ('Cambio de modalidad', 'Cambio de modalidad')], 'Motivo de retiro')
    cambio_estatus = fields.Many2one('cambio.estatus', 'Cambio de estatus')
    school_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', required=True,
                                help='School of the following standard')
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo asignado', required=True,
                               help='School of the following standard', domain="[('centro_gru_id', '=', school_id)]")
    formato_nivel = fields.Selection([('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Tipo de informe', required=True, store=True)
    maestro1 = fields.Many2one('hr.employee', string='Maestro 1', required=True, help='maestro Principal', store=True)
    maestro2 = fields.Many2one('hr.employee', string='Maestro 2', help='Maestro secundario', store=True)
    periodo = fields.Many2one('conectu_centros.periodos', string='Periodo', store=True, readonly=True)
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Modalidad anterior', readonly=True, store=True, compute='_compute_group')
    periodo_new = fields.Many2one('conectu_centros.periodos', string='Periodo', store=True, readonly=True, compute='_compute_group')
    school_id_new = fields.Many2one('conectu_centros.school', 'Nuevo Centro aeioTU',
                                    help='School of the following standard')
    grupo_id_new = fields.Many2one('conectu_centros.grupos', 'Nuevo Grupo',
                                   help='School of the following standard',
                                   domain="[('centro_gru_id', '=', school_id_new)]")
    maestro1_new = fields.Many2one('hr.employee', string='Nuevo Maestro 1', help='Nuevo Maestro 1', readonly=True, store=True, compute='_compute_group')
    maestro2_new = fields.Many2one('hr.employee', string='Nuevo Maestro 2', help='Nuevo Maestro 2', readonly=True, store=True, compute='_compute_group')
    formato_nivel_new = fields.Selection(
        [('Madre Gestante', 'Madre Gestante'), ('Soñadores 0-3', 'Soñadores 0-3'), ('Soñadores 4-6', 'Soñadores 4-6'),
         ('Soñadores 7-12', 'Soñadores 7-12'), ('Caminadores', 'Caminadores'), ('Exploradores', 'Exploradores'),
         ('Aventureros', 'Aventureros'), ('Investigadores', 'Investigadores')], string='Nuevo Tipo de informe', )
    edad_retiro = fields.Char('Edad  la que se retira')
    modalidad_new = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Nueva Modalidad', readonly=True, store=True, compute='_compute_group')
    estado_new = fields.Selection(
        [('Reingreso', 'Reingreso'), ('Retiro', 'Retiro'), ('Cambio', 'Cambio'), ('Matriculacion', 'Matriculado')],
        'Nuevo Estado', )

    @api.model
    def create(self, values):
        historial = super(Historial, self).create(values)
        if historial.estado_new == 'Retiro':
            historial.id_niño.estado = 'Retirado'
        elif historial.estado_new == 'Reingreso':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'maestro2': historial.maestro2_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'modalidad': historial.modalidad_new,
                 'periodo': historial.periodo_new})
        elif historial.estado_new == 'Cambio':
            self.env['conectu_ninos.children'].search([('id', '=', historial.id_niño.id)]).write(
                {'grupo_id': historial.grupo_id_new, 'school_id': historial.school_id_new,
                 'estado': 'Matriculado',
                 'maestro1': historial.maestro1_new,
                 'maestro2': historial.maestro2_new,
                 'formato_nivel': historial.formato_nivel_new,
                 'periodo': historial.periodo_new,
                 'modalidad': historial.modalidad_new})

        return historial

    @api.depends('grupo_id_new')
    def _compute_group(self):
        self.maestro1_new = self.grupo_id_new.maestro.id
        self.maestro2_new = self.grupo_id_new.maestro2.id
        self.modalidad_new = self.grupo_id_new.modalidad
        self.periodo_new = self.grupo_id_new.periodo_id.id


class ChecklistDocumentos(models.Model):
    _name = "conectu_ninos.checklist.documentos"
    _description = "Checklist de los documentos necesarios del niño"

    name = fields.Char('Documento de soporte')


class LineasDocumentos(models.Model):
    _name = "lineas.documentos"
    _description = "Líneas de los documentos agregados"

    documento_id = fields.Many2one('conectu_ninos.checklist.documentos', 'Documento')
    entregado = fields.Boolean('Entregado', default=True)
    niño_id = fields.Many2one('conectu_ninos.children', 'Niño relacionado')


class FamiliasAfectadas(models.Model):
    _name = "familias"
    _description = "N° de familias afectadas"

    centro_id = fields.Many2one('conectu_centros.school', 'Centro aeioTU', help='Centro', readonly=True)
    grupo_id = fields.Many2one('conectu_centros.grupos', 'Grupo', )
    n_matriculados = fields.Integer('N° de niños matriculados', compute='_compute_matriculados')
    n_familias = fields.Integer('N° de familias',)

    def _compute_matriculados(self):
        centros_habiles = self._context.get('allowed_company_ids', [])
        self.n_matriculados = self.env['conectu_ninos.children'].search([('school_id', 'in', centros_habiles),
                                                                         ('school_id.estado', '=', 'activo'),
                                                                         ('estado', '=', 'Matriculado'), ])


class NivelSisben(models.Model):
    _name = "nivel.sisben"
    _description = "Nivel de sisben"

    name = fields.Char('Numero')


class CambioEstatus(models.Model):
    _name = 'cambio.estatus'
    _description = 'Cambio de estatus del niño'

    name = fields.Char("Cambio de estaus")


class EncuentrosGrupalesInherit(models.Model):
    _inherit = "encuentros.grupales"

    asistencia_id = fields.Many2one('asistencia', string="Lista asistencia",
                                    domain=lambda x: [("school_id", "=", x.centro_id.id)])
    n_asistentes = fields.Integer('# de asistentes', compute='_copmute_n_ninos')

    @api.depends('grupo_id', 'asistencia_id')
    def _compute_n_ninos(self):
        for rec in self:
            rec.maestro1 = rec.grupo_id.maestro
            rec.maestro2 = rec.grupo_id.maestro2
            list_ninos = self.env['conectu_ninos.children'].read_group([('grupo_id', '=', rec.grupo_id.id),
                                                                        ('estado', '=', 'Matriculado')], fields=['nombre'],
                                                                       groupby=['nombre'])
            if rec.asistencia_id:
                rec.n_ninos = rec.asistencia_id.total_estudiantes
                rec.n_asistentes = rec.asistencia_id.total_presentes
            else:
                if len(list_ninos) > 0:
                    rec.n_ninos = len(list_ninos)
                    rec.n_asistentes = 0
                else:
                    rec.n_ninos = 0
                    rec.n_asistentes = 0
>>>>>>> 0a10bd8fcca4ac87cfa1e0c7b2760fb00ca4cbd6
