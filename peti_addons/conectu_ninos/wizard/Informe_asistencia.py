from odoo import api, fields, models, _
import io
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError
import xlsxwriter
from odoo.exceptions import UserError
from odoo.tools.misc import xlsxwriter
import base64
from odoo.http import request



class InformeAsistencia(models.TransientModel):
    _name = 'informe.asistencia'

    grupos = fields.Many2many( string='Grupos',comodel_name='conectu_centros.grupos',domain=lambda self: [('id', 'in', self._get_user_centros())])
    @api.model
    def _get_user_centros(self):
         #ajusta lógica es que el usuario esté en el grupo
        maestro =  self.env['hr.employee'].search([('user_id','=',self.env.user.id)])
        grupos = self.env['conectu_centros.grupos'].search([('user_id','=',self.env.user.id)])
        #grupos = maestro.grupos_asignados
        return grupos.ids         
        
    fecha_inicio = fields.Date(string='Fecha Inicio', required=True)
    fecha_fin = fields.Date(string='Fecha Fin',required=True)

    #Descarga archivo xls
    def Download_xls(self):
        if self.fecha_fin < self.fecha_inicio :
            raise UserError("La fecha de inicio no puede ser mayor a la de fin")
        else:
            #filtra por fecha y compañias seleccionadas
            companies = self.env.context['allowed_company_ids']
            domain = [('date','>=',self.fecha_inicio), ('date','<=',self.fecha_fin),('school_id.company_id','in', companies)]
            #Solo valida la compañia si no ha sido seleccionado ningún grupo
            if self.grupos:
                domain.append(('grupo_id', 'in' , self.grupos.ids))            
            asistencias = self.env['asistencia'].search(domain)
            # Agrupar asistencias por grupo
            asistencias_por_grupo = {}
            fechas = set()
            for asistencia in asistencias:
                grupo_id = asistencia.grupo_id.id
                if grupo_id not in asistencias_por_grupo:
                    asistencias_por_grupo[grupo_id] = {
                        'nombre': asistencia.grupo_id.name,
                        'jardin': asistencia.company_id.name,
                        'asistencias': {},
                        'ninos': set()
                    }
                asistencias_por_grupo[grupo_id]['asistencias'][asistencia.date] = asistencia
                fechas.add(asistencia.date)
                for linea in asistencia.lineas_ids:
                    asistencias_por_grupo[grupo_id]['ninos'].add(linea.nino_id.id)
            # Ordenar fechas
            fechas = sorted(list(fechas))
            # Crea el archivo Excel
            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output, {'in_memory': True})
            worksheet = workbook.add_worksheet()
            
            # Escribir encabezados
            worksheet.write(0, 0, 'Jardín')
            worksheet.write(0, 1, 'Grupo')
            worksheet.write(0, 2, 'Estudiante')
            worksheet.write(0, 3, 'Número Documento')
            # Define un formato de fecha
            date_format = workbook.add_format({'num_format': 'dd/mm/yyyy'})
            for col, fecha in enumerate(fechas):
                #se usa para comenzar en 4 e ir de 3 en 3
                col = col * 3 + 4 
                worksheet.write_datetime(0, col, fecha, date_format)
                worksheet.write(0, col + 1, 'Desayuno' + str(fecha))
                worksheet.write(0, col + 2 , 'Almuerzo' + str(fecha))
               
            row = 1
            for grupo_id, grupo_data in asistencias_por_grupo.items():
                #worksheet = workbook.add_worksheet(grupo_data['nombre'][:31])  # Limitar nombre de hoja a 31 caracteres               
                # Escribir datos de niños
                row +=1
                row_inicio_grupo = row    
                i = 1        
                for nino_id in grupo_data['ninos']:              
                    nino = self.env['conectu_ninos.children'].browse(nino_id)
                    worksheet.write(row, 0, grupo_data['jardin'])
                    worksheet.write(row, 1, grupo_data['nombre'])
                    worksheet.write(row, 2, nino.nombre_completo)
                    worksheet.write(row, 3, nino.num_documento)
                    
                    for col, fecha in enumerate(fechas):
                        col = col * 3 + 4                  
                        if fecha in grupo_data['asistencias']:
                            asistencia = grupo_data['asistencias'][fecha]
                            linea = asistencia.lineas_ids.filtered(lambda l: l.nino_id.id == nino_id)
                            if linea:
                                linea = linea[0]
                                worksheet.write(row, col, 1 if linea.presente else 0)
                                worksheet.write(row, col  + 1, 1 if linea.desayuno else 0)
                                worksheet.write(row, col + 2, 1 if linea.almuerzo else 0)
                            else:
                                worksheet.write(row, col, 0)
                            #Realiza la sumatoria de asistencias por fechas y por grupo    
                            if i == len(grupo_data['ninos']):
                                total_asistencias_grupo = sum (1 for x in asistencia.lineas_ids if x.presente)
                                worksheet.write(row + 1 , col, total_asistencias_grupo)       
                        else:
                            worksheet.write(row, col, 0)
                            worksheet.write(row, col  + 1,  0)
                            worksheet.write(row, col + 2, 0)                                                           
                    row += 1
                    i += 1
                
                        
                # Combinar celdas del grupo después de escribir todos los niños
                if row_inicio_grupo < row - 1:  # Asegurarse de que hay más de una fila para combinar
                    worksheet.merge_range(row_inicio_grupo, 0, row - 1, 0, grupo_data['jardin'])
                    worksheet.merge_range(row_inicio_grupo, 1, row - 1, 1, grupo_data['nombre'])
                    # Centrar el texto en las celdas fusionadas
                    format_center = workbook.add_format({'align': 'center', 'valign': 'vcenter'})
                    worksheet.set_row(row_inicio_grupo, 1, format_center)
                    worksheet.set_row(row_inicio_grupo, 0, format_center)

            workbook.close()
            output.seek(0)
            Adjunto = self.env['ir.attachment'].search([('store_fname','=','informe_asistencia.xlsx')])
            if Adjunto:
                Adjunto.write({'name' : f'Asistencia_' + str(self.fecha_inicio) + '_' +str(self.fecha_fin)  +'.xlsx' , 'datas' :base64.b64encode(output.read()) })
            else:
                # Adjuntar el archivo a la respuesta del wizard
                Adjunto = self.env['ir.attachment'].create({
                    'name': f'Asistencia_' + str(self.fecha_inicio) + '_' +str(self.fecha_fin)  +'.xlsx',
                    'type': 'binary',
                    'datas': base64.b64encode(output.read()),
                    'store_fname': 'informe_asistencia.xlsx',
                    'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                })

            # Retornar una acción para descargar el archivo
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content/{Adjunto.id}?download=true',
                'target': 'new',
            }

