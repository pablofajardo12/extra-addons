# See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
import datetime


class Asistencia(models.Model):
    '''Registro de Asistencia.'''

    _name = 'asistencia'
    _description = 'Toma de asistencia'

    name = fields.Char("Nombre", compute="_compute_name")
    user_id = fields.Many2one('res.users', 'Usuario',
                              ondelete="cascade",
                              delegate=True, required=True,
                              help='Usuario')
    school_id = fields.Many2one('conectu_centros.school', "Centro", help="Centro.", required=True)
    grupo_id = fields.Many2one('conectu_centros.grupos', "Grupo", required=True, store=True,
                               help='''Seleccione el grupo''')
    modalidad = fields.Selection([('Institucional', 'Institucional'), ('Familiar', 'En casa')], string='Modalidad', readonly=True, store=True, related="grupo_id.modalidad",)
    maestro1 = fields.Many2one('hr.employee', string='Maestro 1', related="grupo_id.maestro", readonly=True, help='maestro Principal', store=True)
    maestro2 = fields.Many2one('hr.employee', string='Maestro 2', related="grupo_id.maestro2", readonly=True, help='Maestro secundario', store=True)
    periodo_id = fields.Many2one('conectu_centros.periodos', 'Período', related="grupo_id.periodo_id", store=True,
                                 help='Seleccione el período')
    lineas_ids = fields.One2many('asistencia.diaria', 'asistencia_id', help='Líneas de asistencia', string='Líneas de asistencia')
    horas_ids = fields.One2many('asistencia.horas.adicionales', 'asistencia_id', help='Horas adicionales de asistencia', string='Horas adicionales de asistencia')
    date = fields.Date('Fecha', default=fields.Date.today(), required=True)
    mes = fields.Selection(
        [('1', 'Enero'), ('2', 'Febrero'), ('3', 'Marzo'), ('4', 'Abril'), ('5', 'Mayo'), ('6', 'Junio'),
         ('7', 'Julio'),
         ('8', 'Agosto'), ('9', 'Septiembre'), ('10', 'Octubre'), ('11', 'Noviembre'), ('12', 'Diciembre')], 'Mes',
        compute="_compute_mes", store=True)
    lista = fields.Boolean(default=False, string='Si ya tiene la lista de estudiantes')
    total_estudiantes = fields.Integer(string='Total de niños en el grupo', compute="_compute_asistencia", store=True,
                                       help="Estudiantes Presentes", group_operator=False)
    total_presentes = fields.Integer(
        compute="_compute_asistencia",
        string="Asistentes",
        help="Estudiantes Presentes",
    )
    total_ausentes = fields.Integer(
        compute="_compute_asistencia",
        string="Ausentes",
        help="Estudiantes Ausentes",
    )

    def _compute_name(self):
        for rec in self:
            rec.name = rec.grupo_id.name + ': ' + datetime.date.strftime(rec.date, '%d/%m/%Y')

    @api.depends("date")
    def _compute_mes(self):
        for rec in self:
            rec.mes = str(rec.date.month)

    @api.depends('lista')
    def _compute_asistencia(self):
        for rec in self:

            rec.total_estudiantes = 0
            rec.total_presentes = 0
            rec.total_ausentes = 0
            if rec.lista:
                total_ninos = len(rec.lineas_ids)
                rec.total_estudiantes = total_ninos

                total_presentes = self.env['asistencia.diaria'].search_count([('asistencia_id', '=', rec.id),
                                                                              ('presente', '=', True)])
                rec.total_presentes = total_presentes

                total_ausentes = self.env['asistencia.diaria'].search_count(
                    [('asistencia_id', '=', rec.id), ('presente', '=', False)])
                rec.total_ausentes = total_ausentes

    @api.constrains("date")
    def validate_date(self):
        """Constraint to check selected attendance date"""
        if self.date > fields.Date.today():
            raise ValidationError(
                _("Date should be less than or equal to current date!")
            )

    @api.model
    def create(self, vals):
        if vals.get('date'):
            n_asistencias = len(self.env['asistencia'].search(
                [('date', '=', vals.get('date')), ('grupo_id.id', '=', vals.get('grupo_id'))]))
            mes_date = str(datetime.datetime.strptime(vals.get('date'), '%Y-%m-%d').month)
            if n_asistencias > 0:
                raise ValidationError(_("Ya hay registro de asistencia de esta fecha "))
            vals["mes"] = str(mes_date)
        vals['user_id'] = self.env.user.id

        return super(Asistencia, self).create(vals)

    @api.onchange('school_id')
    def _onchange_school_id(self):
        list_grupos = self.env.user.grupo_id.ids
        list_string = ",".join(map(str, list_grupos))
        dominio_grupo = "[('centro_gru_id', '=', " + str(
            self.school_id.id) + "), ('estado', '=', 'activo'), ('id', 'in', [" + list_string + "])]"

        return {'domain': {'grupo_id': dominio_grupo}}

    def traer_ninos(self):
        list_ninos = self.env['conectu_ninos.children'].search([('grupo_id', '=', self.grupo_id.id),
                                                                ('estado', '=', 'Matriculado')])

        for nino in list_ninos:
            existe = self.env['asistencia.diaria'].search_count([('date', '=', self.date), ('nino_id', '=', nino.id)])
            if existe > 0:
                raise ValidationError(_("Ya existe registro de asistencia para esta fecha"))
            self.env['asistencia.diaria'].create({'date': self.date, 'asistencia_id': self.id, 'nino_id': nino.id})

        self.lista = True


class AsistenciaDiaria(models.Model):
    _name = "asistencia.diaria"
    _description = "Asistencia diaria"

    date = fields.Date('Fecha')
    asistencia_id = fields.Many2one("asistencia", "lista de asistencia")
    nino_id = fields.Many2one("conectu_ninos.children", string='Niño')
    presente = fields.Boolean('¿Asistió?', default=True, )
    clasificacion = fields.Many2one("clasificaciones", string='Clasificación',
                                    help='Clasificación de la novedad del niño',
                                    domain="['|', ('tipo', '=', 'Ausencia'), ('tipo', '=', False)]")
    clasificacion_name = fields.Char(related='clasificacion.name', store=True)
    text_otros = fields.Text('Otro ¿Cuál?')
    almuerzo = fields.Boolean('Almuerzo', default=False)
    desayuno = fields.Boolean('Desayuno ', default=False)
    maneja_almuerzo = fields.Boolean('centro maneja almuerzo', compute="_tarifa_almuerzo")
    maneja_desayuno = fields.Boolean('centro maneja desayuno', compute="_tarifa_desayuno")
    almuerzo_mensual = fields.Boolean(string='Fue almuerzo mensual',help='Valida si el check de almuerzo fue marcado debido a que el niño maneja la tarifa de almuerzo mensual', default=False)
    desayuno_mensual = fields.Boolean(string='Fue desayuno mensual',hrlp='Valida si el check de desayuno fue marcado debido a que el niño maneja la tarifa de desayuno mensual', default=False)

    @api.onchange('date')
    def _tarifa_almuerzo(self):
        for rec in self:
            rec.maneja_almuerzo = False
            #Se agrega validación ya qu estaba generando error en producción
            if rec.date:
                tarifa_almuerzo = self.env['school.tarifa'].search([('year','=', rec.date.year),('centro_tar_id','=', rec.asistencia_id.school_id.id), ('Jornada', '=', rec.nino_id.jornada)])
                for tarifa in tarifa_almuerzo:
                    linea_almuerzo = tarifa.detalle_ids.filtered(lambda x: 'almuerzo' in x.concepto_id.name.lower()) 
                    if linea_almuerzo:
                        almuerzo_mensual_nino = self.env['children.tarifa'].search([('year','=',rec.date.year),('month','=',rec.date.month),('children_id','=',rec.nino_id.id)])
                        if almuerzo_mensual_nino:
                            linea_almuerzo_mensual = almuerzo_mensual_nino.detalle_ids.filtered(lambda x:'almuerzo' in x.concepto.lower() and x.periodicidad == 'mensual')
                            if linea_almuerzo_mensual:
                                rec.almuerzo = True
                                rec.almuerzo_mensual = True
                            else:
                                rec.almuerzo_mensual = False
                        rec.maneja_almuerzo = True
                        break
    @api.onchange('date')
    def _tarifa_desayuno(self):
        for rec in self:
            rec.maneja_desayuno = False
            #Se agrega validación ya qu estaba generando error en producción
            if rec.date:
                tarifa_almuerzo = self.env['school.tarifa'].search([('year','=', rec.date.year),('centro_tar_id','=', rec.asistencia_id.school_id.id)])
                for tarifa in tarifa_almuerzo:
                    linea_almuerzo = tarifa.detalle_ids.filtered(lambda x: 'refrigerio' in x.concepto_id.name.lower() or 'desayuno' in x.concepto_id.name.lower())
                    if linea_almuerzo:
                        rec.maneja_desayuno = True
                        break

    
    @api.onchange('presente')
    def _onchange_field(self):
        for rec in self:
            if not rec.presente:
                rec.almuerzo = False
                rec.desayuno = False

    
    

class AsistenciaHorasAdicionales(models.Model):
    _name = "asistencia.horas.adicionales"
    _description = "Horas adicionales de asistencia"

    asistencia_id = fields.Many2one("asistencia", "lista de asistencia")
    nino_id = fields.Many2one("conectu_ninos.children", string='Niño')
    cantidad = fields.Integer('Horas adicionales')   

    
