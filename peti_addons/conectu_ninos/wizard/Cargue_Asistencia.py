from odoo import api, fields, models, _
import xlrd
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError
import openpyxl
import base64
from io import BytesIO
import logging
_logger = logging.getLogger(__name__)



class CargueAsistencia(models.TransientModel):
    _name = 'cargue.asistencia'

    file = fields.Binary('Archivo')

    #Cargue de info a través de archivo xls
    # Plantilla debe ser (Centro,Jardin, No documento, fecha , asistió [1,0],clasificación,motivo)
    def Upload_info(self):
        _logger.info('Inicio funcion importar asistencias  xlsx')
        wb = openpyxl.load_workbook(filename=BytesIO(base64.b64decode(self.file)), read_only=True, data_only=True)
        ws = wb.active
        centros = self.env['conectu_centros.school'].search([])
        ninos = self.env['conectu_ninos.children'].search([])
        clasificaciones = self.env['clasificaciones'].search(['|', ('tipo', '=', 'Ausencia'), ('tipo', '=', False)])
        clasificaciones_by_name = {p.name: p for p in clasificaciones}
        grupo = None
        fecha = None
        # Antes de recorrer el archivo Excel, ordena los datos por las columnas 0, 1 y 2
        sorted_data = sorted(ws.iter_rows(min_row=2, max_row=None, min_col=None, max_col=None, values_only=True), key=lambda x: (x[0], x[1], x[3]))       
        clasificacion_default = next((t for t in clasificaciones if t.name == 'Otras Causas')) 
        for record in sorted_data:
            try:                         
                centro = next((u for u in centros if u.name == record[0]))
                if centro:
                    grupo_act = grupo
                    fecha_act  = fecha                    
                    grupos = self.env['conectu_centros.grupos'].search([('centro_gru_id','=',centro.id)])
                    grupo = next((t for t in grupos if t.name == record[1])) 
                    linea_asistencia = {}
                    nino = next((t for t in ninos if t.num_documento == float(record[2]) and t.grupo_id == grupo)) 
                    fecha = record[3]
                    asiste = 1 if str(record[4]) == '1' else 0
                    linea_asistencia['nino_id']= nino.id
                    linea_asistencia['date']= fecha.date()
                    linea_asistencia['presente']= bool(asiste)
                    #Añade motivo y clasificación si es una no asistencia
                    if not bool(asiste):
                        clasificacion = clasificaciones_by_name.get(record[5])                                   
                        linea_asistencia['clasificacion']=  clasificacion.id  if clasificacion else clasificacion_default.id                  
                        linea_asistencia['text_otros']= str(record[6])  if record[6] else ''                 
                    #Crea asistencia por grupo y fecha
                    if not  grupo_act or grupo_act != grupo or fecha_act != record[3]:
                        asistencia = {}
                        asistencia['school_id'] = centro.id 
                        asistencia['grupo_id'] = grupo.id
                        asistencia['date'] = str(record[3].date()) 
                        asistencia['lineas_ids'] = [(0, 0, linea_asistencia)]
                        asistencia_id = self.env['asistencia'].create(asistencia)
                    else:
                        linea_asitencia_upd = {}
                        linea_asitencia_upd['lineas_ids'] = [(0, 0, linea_asistencia)]
                        asistencia_id.write(linea_asitencia_upd)
            except Exception as e:
                _logger.error('Error al importar ordenes xlsx: %s', e)
                raise UserError(_('Error al importar el archivo. Por favor, revise el archivo y vuelva a intentarlo, recuerda que los datos de Centro, jardin y nino deben estar igual a como están en Odoo \n%s', e))

              




                                
                                

                    