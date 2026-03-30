# See LICENSE file for full copyright and licensing details.

# import time
import datetime

import calendar
import re
import base64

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

EM = (r"[_a-z0-9-]+(\.[_a-z0-9-]+)*@[a-z0-9-]+(\.[a-z0-9-]+)*(\.[a-z]{2,4})$")


def emailvalidation(email):
    """Check valid email."""
    if email:
        email_regex = re.compile(EM)
        if not email_regex.match(email):
            raise ValidationError(_("This seems not to be valid email.\
            Please enter email in correct format!"))


class SchoolSchool(models.Model):
    ''' Defining School Information'''

    _name = 'conectu_centros.school'
    _description = 'Informacion Centro'
    _rec_name = "com_name"

    @api.model
    def fields_get(self, fields=None):
        fields_to_hide = ['partner_id', 'catchall_formatted', 'secondary_color', 'company_id', 'parent_id',
                          'child_ids', 'primary_color', 'catchall_email', 'display_name',
                          'base_onboarding_company_state', 'email_formatted', 'lang', 'report_header',
                          'logo_web', 'logo', 'currency_id',]
        res = super(SchoolSchool, self).fields_get()
        for field in fields_to_hide:
            res[field]['exportable'] = False
        return res

    @api.model
    def _lang_get(self):
        '''Method to get language'''
        languages = self.env['res.lang'].search([])
        return [(language.code, language.name) for language in languages]

    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('conectu_centros', 'static/src/img',
                                         'avatar_centros.jpg')
        return base64.b64encode(open(image_path, 'rb').read())

    company_id = fields.Many2one('res.company', 'Company', ondelete="cascade",
                                 required=True, delegate=True,
                                 help='Company_id of the school')
    com_name = fields.Char('Nombre Centro', related='company_id.name',
                           store=True, help='Nombre Centro')
    fotografia = fields.Binary('Foto', default=_default_image, help='Adjunte fotografia del centro')
    lang = fields.Selection(_lang_get, 'Language',
                            help='''If the selected language is loaded in the
                                system, all documents related to this partner
                                will be printed in this language.
                                If not, it will be English.''')
    # required_age = fields.Integer("Student Admission Age Required", default=6, help='''Minimum required age for student admission''')

    telefono = fields.Char(string='Telefono')
    zona = fields.Selection([('Norte', 'Zona Norte'), ('Centro', 'Zona Centro'), ('Occidente', 'Zona Occidente')],
                            string='Zona')
    fecha_apertura = fields.Date(string='Fecha de Apertura')
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa'),
                                  ('Familiar e Institucional', 'En casa e Institucional')], string='Modalidad',
                                 required=True)
    Tipo_Proyecto = fields.Selection([('aeioTU', 'aeioTU'),('Alianza Educativa', 'Alianza Educativa'), ('Cafam', 'Cafam'),
                                  ('Fundación Apoyar', 'Fundación Apoyar')], string='Tipo Proyecto',
                                 required=True)
    estrato = fields.Selection([('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6')],
                               string='Estrato Socio Económico')
    tipo_centro = fields.Selection([('Publico', 'Público'), ('Privado', 'Privado')], string='Tipo Centro')
    estado = fields.Selection([('activo', 'Activo'), ('inactivo', 'Inactivo')],
                              'Estado', required=True, help='Estado del centro', default='activo')

    area = fields.Char(string='Área construida')
    num_aulas = fields.Char(string='N° de Aulas')
    num_areas_sensoriales = fields.Char(string='N° de Áreas Sensoriales')

    capacidad_fam = fields.Integer(string='Capacidad Familiar')
    capacidad_inst = fields.Integer(string='Capacidad Institucional')
    capacidad_total = fields.Integer(compute='_compute_student_age', string='Total Capacidad', readonly=True,
                                     store=True, help='Calcula la Capacidad total del centro ')

    periodo_ids = fields.One2many('conectu_centros.periodos', 'centro_per_id', 'Períodos',
                                  help='Ingrese los periodos del centro')
    grupo_ids = fields.One2many('conectu_centros.grupos', 'centro_gru_id', 'Grupos',
                                help='Ingrese los grupos del centro')
    programa_ids = fields.One2many('conectu_centros.programas', 'centro_pro_id', 'Participación familias',
                                   help='Programas')
    des_equipo_ids = fields.One2many('conectu_centros.des_equipos', 'centro_des_id', 'Acompañamiento por modalidad',
                                     help='Acompañamiento por modalidad')
    tertulia_ids = fields.One2many('conectu_centros.tertulias', 'centro_ter_id', 'Tertulias y Jornadas del centro',
                                   help='Ingrese la informacion de desarrollo del equipo del centro')
    encuentros_ids = fields.One2many('encuentros.grupales', 'centro_id', 'Encuentros Grupales',
                                     help='Ingrese la informacion de desarrollo del equipo del centro')

    n_matriculados = fields.Integer('N° de niños matriculados', compute='_compute_matriculados')
    n_familias = fields.Integer('N° de familias', )
    #inicio_ano_escolar = fields.Integer("Inicio año escolar") se cambia a tipo fecha
    inicio_ano_escolar = fields.Date("Inicio año escolar")

    tarifas_id = fields.One2many('school.tarifa', 'centro_tar_id', 'Tarifas',
                                  help='Ingrese las tarifas por año')

    def _compute_matriculados(self):
        for rec in self:
            centros_habiles = self._context.get('allowed_company_ids', [])
            matriculados_school = self.env['conectu_ninos.children'].search([('school_id.company_id', 'in', centros_habiles),
                                                                            ('school_id.estado', '=', 'activo'),
                                                                            ('estado', '=', 'Matriculado'),
                                                                            ('school_id', '=', rec.id)])
            rec.n_matriculados = len(matriculados_school)
            dic_ninos = {}
            for nino in matriculados_school:
                hermanos_padre = nino.buscarHermanosPadre(nino)         #buscar todos los hermanos por parte del papá, sin importar el centro
                hermanos_madre = nino.buscarHermanosMadre(nino)         #buscar todos los hermanos por parte de la mamá, sin importar el centro
                if len(hermanos_madre) > 0:
                    for hermanoM in hermanos_madre:
                        esta = False
                        if hermanoM in matriculados_school:      #solo los hermanos en el mismo centro
                            for key in dic_ninos.keys():
                                hermanosM = dic_ninos[key][0]
                                if len(hermanosM) > 0:
                                    for h in hermanosM:
                                        if h == nino.id:
                                            esta = True
                            if not esta:
                                if dic_ninos.get(nino.id):
                                    l = dic_ninos[nino.id][0]
                                    l.append(hermanoM.id)
                                    dic_ninos[nino.id][0] = l
                                else:
                                    dic_ninos[nino.id] = [[hermanoM.id]]
                        else:
                            dic_ninos[nino.id] = [[]]
                else:
                    dic_ninos[nino.id] = [[]]
                if len(hermanos_padre) > 0:
                    for hermanoP in hermanos_padre:
                        esta = False
                        if hermanoP in matriculados_school:  # solo los hermanos en el mismo centro
                            for key in dic_ninos.keys():
                                if key != nino.id:
                                    hermanosP = dic_ninos[key][1]
                                    if len(hermanosP) > 0:
                                        for h in hermanosP:
                                            if h == nino.id:
                                                esta = True
                            if not esta:
                                if dic_ninos.get(nino.id):
                                    l = dic_ninos[nino.id]
                                    if len(l) > 1:
                                        l0 = l[0]
                                        l1 = l[1]
                                        l1.append(hermanoP.id)
                                        l.clear()
                                        l.append(l0)
                                        l.append(l1)
                                        dic_ninos[nino.id] = l
                                    else:
                                        l.append([hermanoP.id])
                                        dic_ninos[nino.id] = l
                                else:
                                    l = [[]]
                                    l.append([hermanoP.id])
                                    dic_ninos[nino.id] = l
                            else:
                                if dic_ninos.get(nino.id):
                                    l = dic_ninos[nino.id]
                                    if len(l) == 1:
                                        l.append([])
                                        dic_ninos[nino.id] = l
                        else:
                            if dic_ninos.get(nino.id):
                                l = dic_ninos[nino.id]
                                l.append([])
                                dic_ninos[nino.id] = l
                else:
                    if dic_ninos.get(nino.id):
                        l = dic_ninos[nino.id]
                        l.append([])
                        dic_ninos[nino.id] = l
                    else:
                        dic_ninos[nino.id] = [[], []]

            rec.n_familias = len(dic_ninos)

    @api.depends('capacidad_fam', 'capacidad_inst')
    def _compute_student_age(self):
        for r in self:
            r.capacidad_total = r.capacidad_fam + r.capacidad_inst

    @api.model
    def create(self, vals):
        '''Inherited create method to assign company_id to school'''
        res = super(SchoolSchool, self).create(vals)
        main_company = self.env.ref('base.main_company')
        res.company_id.parent_id = main_company.id
        Adminajustes = self.env['res.groups'].search([('name', '=', 'Ajustes')]).users
        for user in Adminajustes:
            user.write({'company_ids': [(4, res.company_id.id)]})

        return res

    @api.onchange('modalidad')
    def _onchange_modalidad(self):
        if self.modalidad != 'Familiar e Institucional':
            for grupo in self.grupo_ids:
                grupo.modalidad = self.modalidad


# trae clase de referencia para pestaña en school
class PeriodosCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.periodos"
    _description = "Periodos del centro"

    centro_per_id = fields.Many2one('conectu_centros.school', 'Centro',
                                    help='Student reference')

    year = fields.Char('Año', required=True,
                       help='Año del Período ')
    calendario = fields.Selection([('Calendario A', 'Calendario A'), ('Calendario B', 'Calendario B')],
                                  string='Calendario', required=True)
    name = fields.Char(compute='_asigna_nombre_periodo', string='Nombre Período', help='Nombre del período', store=True)

    estado = fields.Selection([('Vigente', 'Vigente'), ('Cerrado', 'Cerrado')],
                              'Estado', help='Estado Período', default='Vigente')

    @api.depends('year', 'calendario')
    def _asigna_nombre_periodo(self):
        for r in self:
            anio = r.year
            calendario = r.calendario
            r.name = f'PER: {anio} - {calendario}'

    def write(self, vals):
        if vals.get('estado'):
            if vals.get('estado') == 'Cerrado':
                grupos = self.env['conectu_centros.grupos'].search(
                    [('periodo_id', '=', self.id if type(self.id) == int else self.id.origin)])
                listGrupos = ""

                if len(grupos) > 0:
                    for grupo in grupos:
                        listGrupos = listGrupos + grupo.name + ", "
                    listGrupos = listGrupos
                    error_msg = _("Primero debe cambiar el periodo en los grupos: (%s)") % listGrupos
                    raise ValidationError(error_msg)
        else:
            if self.estado == 'Cerrado':
                grupos = self.env['conectu_centros.grupos'].search(
                    [('periodo_id', '=', self.id if type(self.id) == int else self.id.origin)])
                listGrupos = ""

                if len(grupos) > 0:
                    for grupo in grupos:
                        listGrupos = listGrupos + grupo.name + ", "
                    listGrupos = listGrupos
                    error_msg = _("Primero debe cambiar el periodo en los grupos: (%s)") % listGrupos
                    raise ValidationError(error_msg)

        rec = super(PeriodosCentros, self).write(vals)

        return rec


class ProgramasCentros(models.Model):
    ''' Define los programas y la participacion de los padres '''

    _name = "conectu_centros.programas"
    _description = "Registro  de participacion de padres en programas para familias"

    centro_pro_id = fields.Many2one('conectu_centros.school', 'Programa',
                                    help='Student reference')
    fecha_programa = fields.Datetime(string='Fecha y hora')

    tipo_programa_id = fields.Many2one('conectu_centros.tipos_programas', 'Tipo', required=True,
                                       help='Seleccione Tipo de programa')
    descripcion = fields.Text('Descripción', help='Descripcion Programa')
    lugar = fields.Char('Lugar', help='Student last name')

    nparticipantes = fields.Integer("Participantes", default=1, help='Participantes al programa')
    nconvocados = fields.Integer("Convocados", default=1, help='Convocados al programa')
    porc_participantes = fields.Float(compute='_def_porc_participacion', string="Indicador Participación",
                                      readonly=True, help='Porcentaje de participacion de los padres en los encuentros',
                                      stored=True)

    adjunto_programa = fields.Binary(string='Archivo')
    document_name = fields.Char(string="File Name")

    @api.depends('nparticipantes', 'nconvocados')
    def _def_porc_participacion(self):
        '''Method to calculate student age'''

        for rec in self:
            rec.porc_participantes = 0
            if rec.nparticipantes > 0.0:
                rec.porc_participantes = (rec.nparticipantes / rec.nconvocados) * 100


class Des_EquiposCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.des_equipos"
    _description = "Desarrollo de equipos del centro"

    centro_des_id = fields.Many2one('conectu_centros.school', 'Categoría', help='Informacion Desarrollo del equipo')
    name = fields.Selection([('Visitas a aulas y areas sensoriales', 'Visitas a aulas y áreas sensoriales'), (
        'Visitas domiciliarias a maestras Viajeras', 'Visitas domiciliarias a maestras Viajeras')], 'Categoria',
                            help='Informacion de desarrollo del equipo del centro')
    ano = fields.Integer("Año", default=0, help='Asistentes al programa')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes de realizacion del desarrollo del equipo del centro')

    nacompañamientos = fields.Integer("Número de acompañamientos", default=1, help='Número de acompañamientos')
    naulas = fields.Integer("# De Aulas y Áreas(MI) / # de maestras(MF)", default=1, )
    porc_acompañamientos_des = fields.Float(compute='_def_porc_acompañamientos_des', string="Indicador Acompañamientos",
                                            readonly=True, help='Porcentaje de acompañamientos en las aulas y áreas',
                                            stored=True)

    adjunto_des_equipo = fields.Binary(string='Archivo')
    document_name1 = fields.Char(string="File Name")

    @api.depends('nacompañamientos', 'naulas')
    def _def_porc_acompañamientos_des(self):
        '''Method to calculate student age'''
        for rec in self:
            rec.porc_acompañamientos_des = 0
            if rec.nacompañamientos > 0.0:
                rec.porc_acompañamientos_des = (rec.nacompañamientos / rec.naulas) * 100


class tertuliasCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.tertulias"
    _description = "Tertulias y Jornadas Ped. del centro"

    centro_ter_id = fields.Many2one('conectu_centros.school', 'Categoria', help='Informacion Desarrollo del equipo')
    fecha = fields.Date('Fecha')
    mes = fields.Selection(
        [('Enero', 'Enero'), ('Febrero', 'Febrero'), ('Marzo', 'Marzo'), ('Abril', 'Abril'), ('Mayo', 'Mayo'),
         ('Junio', 'Junio'), ('Julio', 'Julio'), ('Agosto', 'Agosto'), ('Septiembre', 'Septiembre'),
         ('Octubre', 'Octubre'), ('Noviembre', 'Noviembre'), ('Diciembre', 'Diciembre')], 'Mes',
        help='Mes de realizacion del desarrollo del equipo del centro')
    tertulias_jornadas = fields.Selection([('Tertulias', 'Tertulias'), ('Jornada Pedagogica', 'Jornada Pedagogica'),
                                           ('Taller', 'Taller'), ('Otro', 'Otro')],
                                          'Tipo Encuentro', help='Tipo de encuentro')
    cual = fields.Char('Otro')
    tema = fields.Char("Tema", help='Tema o titulo del encuentro')
    descripcion = fields.Text('Descripción', help='Descripcion encuentro')

    @api.onchange('tertulias_jornadas')
    def _onchange_jornada(self):
        if self.tertulias_jornadas != 'Otro':
            self.cual = ''


# agregar clase gestion familias
class GruposCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.grupos"
    _description = "Grupos del centro"

    centro_gru_id = fields.Many2one('conectu_centros.school', 'Centro', help='Centro reference')
    company_id = fields.Many2one(related='centro_gru_id.company_id', string='Compañia')
    user_id = fields.Many2many('res.users', column1='grupo_id', column2='user_id', string='Usuario')
    name = fields.Char('Nombre', required=True, help='Nombre Grupo')
    periodo_id = fields.Many2one('conectu_centros.periodos', 'Período', required=True,
                                 help='Período academico asignado')
    maestro = fields.Many2one('hr.employee', 'Maestro 1', required=True, )
    maestro2 = fields.Many2one('hr.employee', 'Maestro 2')
    estado = fields.Selection([('activo', 'Activo'), ('inactivo', 'Inactivo')],
                              'Estado', help='Student gender', default='activo')
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Modalidad',
                                 required=True)
    n_ninos = fields.Integer("# Niños", compute="_compute_n_ninos")

    # @api.constrains('name')
    # def _check_group_name(self):
    #     for rec in self:
    #         list_groups = rec.centro_gru_id.grupo_ids - rec
    #         group_names = [x.upper() for x in list_groups.mapped('name')]
    #         if rec.name.upper() in group_names:
    #             raise ValidationError(_('No puede repetir el nombre del grupo %r', rec.name))

    @api.model
    def create(self, vals):
        centro = self.env['conectu_centros.school'].search([('id', '=', vals['centro_gru_id'])])
        if centro.modalidad != 'Familiar e Institucional':
            vals['modalidad'] = centro.modalidad
        list_groups = centro.grupo_ids
        group_names = [x.upper().split('-')[0] for x in list_groups.mapped('name')].count(vals['name'].upper())
        vals['name'] = vals['name'] + '-' + str(group_names + 1)
        grupo = super(GruposCentros, self).create(vals)
        Adminajustes = self.env['res.groups'].search([('name', '=', 'Ajustes')]).users
        for user in Adminajustes:
            user.write({'grupo_id': [(4, grupo.id)]})
        if self.env.user.id not in grupo.user_id.ids:
            grupo.write({'user_id': [(4, self.env.user.id)]})

        return grupo

    def _compute_n_ninos(self):
        for rec in self:
            n_ninos = self.env['conectu_ninos.children'].search([('estado', '=', 'Matriculado'),
                                                                 ('grupo_id', '=', rec.id)])
            if rec.estado == "inactivo":
                rec.n_ninos = 0
            else:
                rec.n_ninos = len(n_ninos)

    _sql_constraints = [
        ('name_unique', 'UNIQUE(model, name)', "Field names must be unique per model."),
        ('size_gt_zero', 'CHECK (size>=0)', 'Size of the field cannot be negative.'),
    ]


class TiposProgramas(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.tipos_programas"
    _description = "Tipos de programas para participacion de las familias"

    name = fields.Char('Nombre', required=True, help='Nombre del tipo de programa ')
    # periodo_id = fields.Many2one('conectu_centros.periodos', 'Periodo', required=True, help='Periodo academico asignado')


# Clase para personalizar el modulo Empleados/educadores
class CustomEmpleados(models.Model):
    _name = 'hr.employee'
    _inherit = 'hr.employee'

    fecha_ingreso = fields.Date("Fecha Ingreso", help='Fecha de ingreso del colaborador')
    estado = fields.Selection([('Activo', 'Activo'), ('Inactivo', 'Inactivo')], 'Estado', help='Estado del Educador',
                              default='Activo')
    direccion_personal = fields.Char("Direccion Personal", help='Direccion Personal del colaborador')
    # telefono_personal   = fields.Char( "Telefono Personal", help='Telefono Personal del colaborador')
    tipo_documento = fields.Selection([('Cédula de Ciudadania', 'Cédula'), ('Tarjeta Identidad', 'Tarjeta Identidad'),
                                       ('Cédula Extranjeria', 'Cédula Extranjeria'),
                                       ('Registro Civil', 'Registro Civil de nacimiento (NUIP)'),
                                       ('Identificación Extranjera', 'Identificación Extranjeria'),
                                       ('Pasaporte', 'Pasaporte'), ('Certificado Cabildo', 'Certificado Cabildo')],
                                      string='Tipo Documento')
    nivel_educativo = fields.Selection(
        [('Primaria', 'Primaria'), ('Bachillerato', 'Bachillerato'), ('Tecnico', 'Técnico'),
         ('Tecnologico', 'Tecnologico'), ('Profesional', 'Profesional'), ('Postgrado', 'Postgrado')], 'Nivel Estudio',
        help='Seleccion el nivel de estudios del contacto')
    grupos_asignados = fields.One2many('conectu_centros.grupos', 'maestro', 'Grupos asignados', compute='_compute_grupos')
    psicosocial = fields.Boolean('Profesional Psicosocial')
    marital = fields.Selection(selection_add=[('unión libre', 'Unión libre')])
            
    def write(self, vals):
        if vals.get('estado'):
            if vals.get('estado') == 'Inactivo':
                grupos = self.env['conectu_centros.grupos'].search(
                    ['|', ('maestro', '=', self.id if type(self.id) == int else self.id.origin),
                     ('maestro2', '=', self.id if type(self.id) == int else self.id.origin)])
                listGrupos = ""

                if len(grupos) > 0:
                    for grupo in grupos:
                        listGrupos = listGrupos + grupo.name + ", "
                    listGrupos = listGrupos
                    error_msg = _("Primero debe cambiarlo en los grupos: (%s)") % listGrupos
                    raise ValidationError(error_msg)

        rec = super(CustomEmpleados, self).write(vals)

        return rec

    def _compute_grupos(self):
        grupos = self.env['conectu_centros.grupos'].search(['|', ('maestro', '=', self.id), ('maestro2', '=', self.id)])
        self.grupos_asignados = grupos


class EncuentrosGrupales(models.Model):
    _name = 'encuentros.grupales'
    _description = 'Encuentros grupales por grupos'

    centro_id = fields.Many2one('conectu_centros.school')
    company_id = fields.Many2one(related='centro_id.company_id')
    fecha = fields.Datetime('Fecha y hora')
    lugar = fields.Char('Lugar')
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')],
                                 related='grupo_id.modalidad', string='Modalidad')
    grupo_id = fields.Many2one('conectu_centros.grupos', string='Grupo', domain="[('centro_gru_id','=',centro_id)]")
    maestro1 = fields.Many2one('hr.employee', string='Maestro 1', compute='_compute_n_ninos')
    maestro2 = fields.Many2one('hr.employee', string='Maestro 2', compute='_compute_n_ninos')
    n_ninos = fields.Integer('# de Niños/Madres Gestantes', compute='_compute_n_ninos', store=True)
    n_asistentes = fields.Integer('# de asistentes')
    indicador_asistentes = fields.Char('Indicador de asistentes', compute="_compute_indicador")

    @api.depends('grupo_id')
    def _compute_n_ninos(self):
        self.maestro1 = self.grupo_id.maestro
        self.maestro2 = self.grupo_id.maestro2
        list_ninos = self.env['conectu_ninos.children'].read_group([('grupo_id', '=', self.grupo_id.id),
                                                                    ('estado', '=', 'Matriculado')], fields=['nombre'],
                                                                   groupby=['nombre'])
        if len(list_ninos) > 0:
            self.n_ninos = len(list_ninos)
        else:
            self.n_ninos = 0

    @api.depends('n_asistentes')
    def _compute_indicador(self):
        for rec in self:
            if rec.n_asistentes == 0:
                rec.indicador_asistentes = 0
            else:
                numero = (100 * rec.n_asistentes) / rec.n_ninos
                rec.indicador_asistentes = str(round(numero, 1)) + '%'
