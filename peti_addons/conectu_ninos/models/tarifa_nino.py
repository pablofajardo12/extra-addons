from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.modules import get_module_resource

import datetime


class Ninotarifa(models.Model):
    '''Defining a student information.'''

    _name = 'children.tarifa'

    _rec_name = "name"

    name = fields.Char(string='Nombre', compute='_compute_name', store=True)

    year = fields.Char('Año', required=True,
                       help='Año ',default=lambda self: str(fields.Date.today().year))
    month = fields.Selection(selection=[('1', 'Enero'), ('2', 'Febrero'), ('3', 'Marzo'), ('4', 'Abril'), ('5', 'Mayo'), ('6', 'Junio'),
         ('7', 'Julio'),('8', 'Agosto'), ('9', 'Septiembre'), ('10', 'Octubre'), ('11', 'Noviembre'), ('12', 'Diciembre')], string="Mes", copy=False)  

    children_id = fields.Many2one('conectu_ninos.children', string='Niño',index=True, required=True,  ondelete="cascade", )

    detalle_ids = fields.One2many('children.tarifa.line', 'tarifa_nino_id', string='Detalles Tarifa', copy=True,)

    tipo_tarifa = fields.Selection([
        ('anual', 'Anual'),
        ('mensual', 'Mensual')
    ], string="Tipo de Tarifa", required=True, default='mensual')

    jornada = fields.Selection(related='children_id.jornada', string='Jornada', readonly=True)

    total = fields.Integer('total', compute='_compute_total_tarifa')

    adicional_asistencia = fields.Integer('Valor Adicional asistencias', help='Valor calculado con el total de lo registrado en asistencias ( desayuno, almuerzo, horas adicionales)',compute='_compute_total_asistencia', copy=False)

   

    def action_open_detalle_tarifa_nino_form(self):
        form_view_id = self.env.ref(
            'conectu_ninos.view_detalle_tarifa_nino_form').id
        return {
            'type': 'ir.actions.act_window',
            'name': 'Detalles tarifa',
            'res_model': 'children.tarifa',
            'view_mode': 'form',
            'res_id': self.id,  # ID del registro actual
            'target': 'new',
            'views': [(form_view_id, 'form')],
        }

    @api.model
    def default_get(self, fields_list):
        res = super(Ninotarifa, self).default_get(fields_list)
        if self.env.context.get('default_tipo_tarifa'):
            res['tipo_tarifa'] = self.env.context.get('default_tipo_tarifa')
        return res
    
    @api.depends('detalle_ids')
    def _compute_total_tarifa(self):
        for rec in self:
            rec.total = 0
            for line in rec.detalle_ids:
                rec.total += line.total 
            rec.total += rec.total_asistencia() if rec.month else 0
    @api.depends('detalle_ids')
    def _compute_total_asistencia(self):
        for rec in self:           
            rec.adicional_asistencia = rec.total_asistencia() if rec.month else 0
            

    #Calcular lo adicional por asistencias (horas adicionales, almuerzo y desayuno diario)
    def total_asistencia(self):
         # Convertir el mes y año a enteros
        mes = int(self.month)
        anio = int(self.year)
        
        # Obtener el primer día del mes
        Inicio_mes = datetime.date(anio, mes, 1)
        # Obtener el último día del mes
        if mes == 12:
            siguiente_mes = datetime.date(anio + 1, 1, 1)
        else:
            siguiente_mes = datetime.date(anio, mes + 1, 1)
        Fin_mes = siguiente_mes - datetime.timedelta(days=1)
        total_adic = 0
        #consulta tarifas para cálculos
        Tarifa_centro = self.env['school.tarifa'].search([('year','=', self.year),('centro_tar_id','=', self.children_id.school_id.id)])
        linea_horas_adic = Tarifa_centro.detalle_ids.filtered(lambda x: 'horas' in x.concepto_id.name.lower())
        tarifa_almuerzo_dia = Tarifa_centro.detalle_ids.filtered(lambda x: 'almuerzo' in x.concepto_id.name.lower() and x.concepto_id.periodicidad == 'diario')
        tarifa_desayuno_dia = Tarifa_centro.detalle_ids.filtered(lambda x: 'desayuno' in x.concepto_id.name.lower() and x.concepto_id.periodicidad == 'diario')

        #Asistencias del mes para el niño
        Asisencias = self.env['asistencia.diaria'].search([('date', '>=', Inicio_mes),('date', '<=', Fin_mes),('nino_id', '=', self.children_id.id)])
        #Suma horas adicionales
        for asistencia in Asisencias:
            horas_Adic = asistencia.asistencia_id.horas_ids.filtered(lambda x: x.nino_id == self.children_id)          
            if horas_Adic and linea_horas_adic:  
                    total_adic += sum(h.cantidad for h in horas_Adic) * linea_horas_adic[0].valor
            #Valida si el niño tuvo almuerzos registrados que no provinieran de almuerzo mensual
            almuerzo = asistencia.almuerzo and not asistencia.almuerzo_mensual
            if almuerzo and tarifa_almuerzo_dia:
                total_adic += tarifa_almuerzo_dia[0].valor
            #Valida si el niño tuvo desayunos registrados que no provinieran de almuerzo mensual
            desayuno = asistencia.desayuno and not asistencia.desayuno_mensual
            if desayuno and tarifa_desayuno_dia:
                total_adic += tarifa_desayuno_dia[0].valor

        return total_adic


    @api.constrains('year', 'children_id','month')
    def _check_unique_tarifa(self):
        for record in self:
            if self.search_count([('year', '=', record.year), ('children_id', '=', record.children_id.id), ('month' , '=' , record.month)]) > 1:
                #Valida si la tarifa es mensual, que no encuentre una con el mismo mes 
                if record.month:
                    raise ValidationError('La tarifa ya existe para este año y mes.')
                #si la tarifa es mensual y no tiene seleccionado aún mes, la permita guardar así, se usa para duplicar registros
                if record.tipo_tarifa != 'mensual':
                    raise ValidationError('La tarifa ya existe para este año y niño.')

    @api.depends('year', 'month' , 'children_id')
    def _compute_name(self):
        for record in self:
            mes = record.month if record.month else ''
            anio = record.year if record.year else ''
            record.name = record.children_id.nombre_completo + ' ' + anio  + ' ' + mes   if record.children_id else ''


    



    