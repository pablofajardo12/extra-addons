# See LICENSE file for full copyright and licensing details.

# import time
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
    def _lang_get(self):
        '''Method to get language'''
        languages = self.env['res.lang'].search([])
        return [(language.code, language.name) for language in languages]
    
    @api.model
    def _default_image(self):
        '''Method to get default Image'''
        image_path = get_module_resource('base', 'static/img',
                                         'res_partner_1-image.png')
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
    #required_age = fields.Integer("Student Admission Age Required", default=6, help='''Minimum required age for student admission''')

    telefono = fields.Char(string='Telefono')
    zona = fields.Selection([('Norte','Zona Norte'),('Centro','Zona Centro'),('Occidente','Zona Occidente')],string='Zona')
    calendario = fields.Selection([('A','Calendario A'),('B','Calendario B')],string='Calendario')
    fecha_apertura = fields.Date(string='Fecha de Apertura')
    modalidad = fields.Selection([('Institucional','Institucional'),('Familiar','En casa'),('Familiar e Institucional','En casa e Institucional')],string='Modalidad')
    estrato = fields.Selection([('1','1'),('2','2'),('3','3'),('4','4'),('5','5'),('6','6')],string='Estrato Socio Económico')
    tipo_centro = fields.Selection([('Publico','Público'),('Privado','Privado')], string='Tipo Centro')
    estado = fields.Selection([('activo', 'Activo'), ('inactivo', 'Inactivo')],
                              'Estado', required=True, help='Estado del centro')

    area = fields.Char(string='Area construida')
    num_aulas = fields.Char(string='N° de Aulas')
    num_areas_sensoriales = fields.Char(string='N° de Áreas Sensoriales')

    capacidad_fam = fields.Integer(string='Capacidad Familiar')
    capacidad_inst = fields.Integer(string='Capacidad Institucional')
    capacidad_total = fields.Integer(compute='_compute_student_age', string='Total Capacidad', readonly=True, store=True, help='Calcula la Capacidad total del centro ')
    asistencia = fields.Selection([('Institucional','Institucional'),('aeioTU en Casa','aeioTU en Casa')], string='Asistencia')
    asistencia_encasa = fields.Selection([('Encuentros en el Hogar','Encuentros en el Hogar'),('Encuentros Grupales','Encuentros Grupales')], string='Asistencia aeioTU en casa')


    periodo_ids = fields.One2many('conectu_centros.periodos', 'centro_per_id', 'Periodos', help='Ingrese los periodos del centro')
    grupo_ids = fields.One2many('conectu_centros.grupos', 'centro_gru_id', 'References', help='Ingrese los grupos del centro')
    programa_ids = fields.One2many('conectu_centros.programas', 'centro_pro_id', 'Programas', help='Ingrese los periodos del centro')
    des_equipo_ids = fields.One2many('conectu_centros.des_equipos', 'centro_des_id', 'Desarrollo de Equipos', help='Ingrese la informacion de desarrollo del equipo del centro')
    tertulia_ids = fields.One2many('conectu_centros.tertulias', 'centro_ter_id', 'Tertulias y Jornadas del centro', help='Ingrese la informacion de desarrollo del equipo del centro')

    @api.depends('capacidad_fam','capacidad_inst')
    def _compute_student_age(self):
        for r in self:
            r.capacidad_total = r.capacidad_fam + r.capacidad_inst

    @api.model
    def create(self, vals):
        '''Inherited create method to assign company_id to school'''
        res = super(SchoolSchool, self).create(vals)
        main_company = self.env.ref('base.main_company')
        res.company_id.parent_id = main_company.id
        return res

# trae clase de referencia para pestaña en school 
class PeriodosCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.periodos"
    _description = "Periodos del centro"
    
    centro_per_id = fields.Many2one('conectu_centros.school', 'Periodo',
                                   help='Student reference')

    year = fields.Char('Año', required=True,
                        help='Año del Periodo ')
    calendario = fields.Selection([('Calendario A','Calendario A'),('Calendario B','Calendario B')],string='Calendario', required= True)
    name = fields.Char(compute='_asigna_nombre_periodo',string='Nombre Periodo', help='Nombre del periodo',store=True)

    estado = fields.Selection([('Vigente', 'Vigente'), ('Cerrado', 'Cerrado')],
                              'Estado',  help='Estado Periodo')
    
    @api.depends('year','calendario')
    def _asigna_nombre_periodo(self):
        for r in self:
            anio = r.year
            calendario = r.calendario
            r.name = f'PER: {anio} - {calendario}'

   

   # def _asigna_nombre_periodo(self, cr, uid, vals, context=None):
    #    name = str(vals['first_name'] or '') + ' ' +str(vals['last_name'] or '')
    #    vals['name'] = name
    #    return super(sample_model, self).create(cr, uid, vals, context=context)

class ProgramasCentros(models.Model):
    ''' Define los programas y la participacion de los padres '''

    _name = "conectu_centros.programas"
    _description = "Registro  de participacion de padres en programas para familias"

    centro_pro_id = fields.Many2one('conectu_centros.school', 'Programa',
                                   help='Student reference')
    fecha_programa = fields.Datetime(string='Fecha y hora')

    tipo_programa_id = fields.Many2one('conectu_centros.tipos_programas', 'Tipo', required=True, help='Seleccione Tipo de programa')
    descripcion = fields.Text('Descripción', help='Descripcion Programa')
    lugar = fields.Char('Lugar', help='Student last name')
    
    nparticipantes = fields.Integer("Participantes", default=1, help='Participantes al programa')
    nconvocados = fields.Integer("Convocados", default=1, help='Convocados al programa')
    porc_participantes = fields.Float(compute='_def_porc_participacion', string="Indicador Participación",
                         readonly=True, help='Porcentaje de participacion de los padres en los encuentros', stored=True)
 
    adjunto_programa = fields.Binary(string='Archivo')
    document_name = fields.Char(string="File Name")

    @api.depends('nparticipantes','nconvocados')
    def _def_porc_participacion(self):
            '''Method to calculate student age'''
            
            for rec in self:
                rec.porc_participantes = 0
                if rec.nparticipantes > 0.0:
                    rec.porc_participantes = (rec.nparticipantes/rec.nconvocados)*100


class Des_EquiposCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.des_equipos"
    _description = "Desarrollo de equipos del centro"

    centro_des_id = fields.Many2one('conectu_centros.school','Categoria', help='Informacion Desarrollo del equipo')
    name = fields.Selection([('Visitas a aulas y areas sensoriales', 'Visitas a aulas y areas sensoriales'), ('Visitas domiciliarias a maestras Viajeras','Visitas domiciliarias a maestras Viajeras')], 'Categoria',  help='Informacion de desarrollo del equipo del centro')
    ano = fields.Integer("Año", default=0, help='Asistentes al programa')
    mes = fields.Selection([('Enero', 'Enero'),('Febrero','Febrero'),('Marzo','Marzo'),('Abril','Abril'),('Mayo','Mayo'),('Junio','Junio'),('Julio','Julio'),('Agosto','Agosto'),('Septiembre','Septiembre'),('Octubre','Octubre'),('Noviembre','Noviembre'),('Diciembre','Diciembre')],'Mes',  help='Mes de realizacion del desarrollo del equipo del centro')
    
    nacompañamientos = fields.Integer("Numero de acompañamientos", default=1, help='Numero de acompañamientos')
    naulas = fields.Integer("# De Aulas y Áreas(MI/MF)", default=1, help='Numero de aulas y areas')
    porc_acompañamientos_des = fields.Float(compute='_def_porc_acompañamientos_des', string="Indicador Acompañamientos",
                         readonly=True, help='Porcentaje de acompañamientos en las aulas y areas', stored=True)
    
    adjunto_des_equipo = fields.Binary(string='Archivo')
    document_name1 = fields.Char(string="File Name")

    @api.depends('nacompañamientos','naulas')
    def _def_porc_acompañamientos_des(self):
            '''Method to calculate student age''' 
            for rec in self:
                rec.porc_acompañamientos_des = 0
                if rec.nacompañamientos > 0.0:
                    rec.porc_acompañamientos_des = (rec.nacompañamientos/rec.naulas)*100


class tertuliasCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.tertulias"
    _description = "Tertulias y Jornadas Ped. del centro"

    centro_ter_id = fields.Many2one('conectu_centros.school','Categoria', help='Informacion Desarrollo del equipo') 
    mes = fields.Selection([('Enero', 'Enero'),('Febrero','Febrero'),('Marzo','Marzo'),('Abril','Abril'),('Mayo','Mayo'),('Junio','Junio'),('Julio','Julio'),('Agosto','Agosto'),('Septiembre','Septiembre'),('Octubre','Octubre'),('Noviembre','Noviembre'),('Diciembre','Diciembre')],'Mes',  help='Mes de realizacion del desarrollo del equipo del centro')
    tertulias_jornadas = fields.Selection([('Tertulias', 'Tertulias'),('Jornada Pedagogica', 'Jornada Pedagógica')],'Tipo Encuentro',help='Tipo de encuentro')
    tema = fields.Char("Tema", help='Tema o titulo del encuentro')
    descripcion = fields.Text('Descripción', help='Descripcion encuentro')


#agregar clase gestion familias
class GruposCentros(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.grupos"
    _description = "Grupos del centro"

    centro_gru_id = fields.Many2one('conectu_centros.school', 'Centro', help='Student reference')
    name = fields.Char('Nombre', required=True, help='Nombre Grupo ')
    periodo_id = fields.Many2one('conectu_centros.periodos', 'Periodo', required=True, help='Periodo academico asignado')
    nivel = fields.Char('Nivel', help='Student last name')
    maestro = fields.Many2one('hr.employee', 'Educador asignado', required=True, help='School of the following standard')
    estado = fields.Selection([('activo', 'Activo'), ('inactivo', 'Inactivo')],
                              'Estado',  help='Student gender')
    modalidad = fields.Selection([('Institucional','Institucional'),('Familiar','En casa'),('Familiar e Institucional','En casa e Institucional')],string='Modalidad')



class TiposProgramas(models.Model):
    ''' Defining a student reference information '''

    _name = "conectu_centros.tipos_programas"
    _description = "Tipos de programas para participacion de las familias"
    
    name = fields.Char('Nombre', required=True, help='Nombre del tipo de programa ')
    #periodo_id = fields.Many2one('conectu_centros.periodos', 'Periodo', required=True, help='Periodo academico asignado')

#Clase para personalizar el modulo Empleados/educadores
class CustomEmpleados(models.Model):
    _name = 'hr.employee'
    _inherit ='hr.employee' 

    fecha_ingreso = fields.Date( "Fecha Ingreso", help='Fecha de ingreso del colaborador')
    estado = fields.Selection([('Activo', 'Activo'),('Inactivo', 'Inactivo')],'Estado',help='Estado del Empleado')
    direccion_personal   = fields.Char( "Direccion Personal", help='Direccion Personal del colaborador')
#telefono_personal   = fields.Char( "Telefono Personal", help='Telefono Personal del colaborador')
    tipo_documento = fields.Selection([('Cédula de Ciudadania','Cédula'),('Tarjeta Identidad','Tarjeta Identidad'),('Cédula Extranjeria','Cédula Extranjeria'),('Registro Civil','Registro Civil de nacimiento (NUIP)'),('Identificación Extranjera','Identificación Extranjeria'),('Pasaporte','Pasaporte'),('Certificado Cabildo','Certificado Cabildo')],string='Tipo Documento')
    nivel_educativo = fields.Selection([('Primaria', 'Primaria'),('Bachillerato', 'Bachillerato'),('Tecnico', 'Técnico'),('Tecnologico', 'Tecnologico'),('Profesional', 'Profesional'),('Postgrado', 'Postgrado')],'Nivel Estudio',help='Seleccion el nivel de estudios del contacto')

