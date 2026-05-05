from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.osv.expression import OR
from collections import OrderedDict
from operator import itemgetter
from odoo.tools import groupby as groupbyelem
from odoo.exceptions import AccessError, MissingError
import base64
import traceback
import json
import pandas as pd
import matplotlib.pyplot as plt
from math import pi
from io import BytesIO
import logging

_logger = logging.getLogger(__name__)

class CustomerPortal(CustomerPortal):

    def _children_domain(self):
        return [
            '|', '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of',
             [request.env.user.partner_id.id]),
        ]

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if 'children_count' in counters:
            values['children_count'] = request.env['conectu_ninos.children'].sudo().search_count(self._children_domain()) \
                if request.env['conectu_ninos.children'].check_access_rights('read', raise_exception=False) else 0
        return values

    def _children_get_page_view_values(self, children, access_token, **kwargs):
        documents = children.checklist_documentos_ids.mapped('documento_id')
        
        # Lista de todos los modelos donde pueden existir informes de seguimiento
        modelos_seguimiento = [
            'conectu_ninos.seg_ninos0203',
            'conectu_ninos.seg_ninos0304',
            'conectu_ninos.seg_ninos0405',
            'conectu_ninos.seg_ninos1224',
            'conectu_ninos.seg_investigadores',
            'conectu_ninos.seg_exploradores',
            'conectu_ninos.seg_aventureros',
            'conectu_ninos.seg_caminadores',
        ]

        informes = []
        for modelo in modelos_seguimiento:
            # Buscamos registros asociados al niño actual (usando el ID del campo relacional)
            registros = request.env[modelo].sudo().search([('nino_seg_id', '=', children.id)])
            if registros:
                informes.extend(registros)

        values = {
            'page_name': 'child',
            'child': children,
            'available_documents': documents,
            'informes': informes,  # Aquí pasamos la lista combinada a la vista XML
        }

        return self._get_page_view_values(children, access_token, values, 'my_children_history', False, **kwargs)

    @http.route(['/my/children', '/my/children/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_children(self, page=1, sortby=None, filterby=None, search=None, search_in='name', **kw):
        values = self._prepare_portal_layout_values()
        Children = request.env['conectu_ninos.children']

        searchbar_sortings = {
            'name': {'label': _('Name'), 'order': 'nombre_completo'},
            'school': {'label': _('School'), 'order': 'school_id'},
            'grupo': {'label': _('Group'), 'order': 'grupo_id'},
        }

        searchbar_filters = {
            'all': {'label': _('All'), 'domain': []},
        }

        searchbar_inputs = {
            'name': {'input': 'name', 'label': _('Search <span class="nolabel"> (in Name)</span>')},
            'school': {'input': 'school', 'label': _('Search in School')},
            'grupo': {'input': 'grupo', 'label': _('Search in Group')},

        }

        # default sort by value
        if not sortby:
            sortby = 'name'
        order = searchbar_sortings[sortby]['order']

        # default filter by value
        if not filterby:
            filterby = 'all'
        domain = searchbar_filters.get(
            filterby, searchbar_filters.get('all'))['domain']

        # search
        if search and search_in:
            search_domain = []
            if search_in in ('name', 'all'):
                search_domain = OR(
                    [search_domain, [('nombre_completo', 'ilike', search)]])
            if search_in in ('school', 'all'):
                search_domain = OR(
                    [search_domain, [('school_id', 'ilike', search)]])
            if search_in in ('grupo', 'all'):
                search_domain = OR(
                    [search_domain, [('grupo_id', 'ilike', search)]])

            domain += search_domain

        domain += self._children_domain()

        # children count
        children_count = Children.sudo().search_count(domain)
        # pager
        pager = portal_pager(
            url="/my/children",
            url_args={'sortby': sortby, 'filterby': filterby,
                      'search': search, 'search_in': search_in},
            total=children_count,
            page=page,
            step=self._items_per_page
        )

        # content according to pager and archive selected
        children = Children.sudo().search(
            domain, order=order, limit=self._items_per_page, offset=pager['offset'])
        request.session['my_children_history'] = children.ids[:100]

        values.update({
            'children': children,
            'page_name': 'children',
            'pager': pager,
            'default_url': '/my/children',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
            'searchbar_filters': OrderedDict(sorted(searchbar_filters.items())),
            'filterby': filterby,
            'searchbar_inputs': searchbar_inputs,
            'search_in': search_in,
            'search': search,

        })
        return request.render("conectu_ninos_portal.portal_my_children", values)

    # auth="public" if you want public access
    @http.route(['/my/children/<int:children_id>'], type='http', auth="user", website=True)
    def portal_my_children_details(self, children_id=None, access_token=None, **kw):

        try:
            children_sudo = self._document_check_access(
                'conectu_ninos.children', children_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        values = self._children_get_page_view_values(
            children_sudo, access_token, **kw)
        return request.render("conectu_ninos_portal.portal_my_children_details", values)

    @http.route('/my/children/upload_document', type='http', auth="user", website=True, methods=['POST'], csrf=False)
    def upload_document(self, linea_id, attachment, **kw):
        print("************** linea_id", linea_id)
        try:
            if attachment and linea_id:
                # Leer el archivo UNA SOLA VEZ
                try:
                    file_content = attachment.stream.read()
                except AttributeError:
                    file_content = attachment.read()

                # Validar el tamaño usando el contenido del archivo
                max_size = 10 * 1024 * 1024  # 10MB
                if len(file_content) > max_size:
                    return json.dumps({'error_message': 'El archivo es demasiado grande. El tamaño máximo permitido es de 10MB.'})

                if not attachment.filename.lower().endswith(('.pdf','.jpg','.png','.jpeg')):
                    return json.dumps({'error_message': 'Solo se permiten archivos PDF o imagenes.'})
                
                # Validar si el archivo está vacío
                if not file_content:
                    return json.dumps({'error_message': 'No se ha seleccionado ningún archivo o el archivo está vacío.'})

                # Buscar la línea de documento
                linea = request.env['lineas.documentos'].browse(int(linea_id))
                
                # Validar que el usuario tiene acceso a esta línea
                if not linea.exists():
                    return json.dumps({'error_message': 'Documento no encontrado.'})
                
                # Verificar que el usuario tiene acceso al niño asociado a esta línea
                if not self._children_domain():
                    return json.dumps({'error_message': 'No tiene permiso para subir este documento.'})

                vals = {}

                # Crear el attachment usando el contenido del archivo
                attachment_id = self._create_attachment(
                    file_content, 
                    attachment.filename, 
                    linea.documento_id.name, 
                    linea=linea
                ).id

                vals['attachment_id'] = attachment_id
                vals['entregado'] = True
                linea.write(vals)

                return json.dumps({'attachment_id': attachment_id})

        except Exception as e:
            # Log el error para debugging
            _logger.error("Error al subir documento: %s", str(e))
            traceback.print_exc()
            return json.dumps({'error': str(e) or "Error al subir el archivo."})

    # Agregar file_content como argumento
    def _create_attachment(self, file_content, filename, document_name, linea=None):
        # file_content = attachment.read() # Eliminar esta línea, ya que file_content se recibe como argumento
        vals = {
            # Usar filename del argumento
            'name': f"{document_name}_{filename}",
            'datas': base64.b64encode(file_content),
            'res_model': 'lineas.documentos',  # Modelo al que se vincula
            'res_id': linea.id if linea else 0,  # Vincular la linea si existe, si no a child
            'public': True # SE indica que el documento queda publico, para que los usuarios portal puedan verlo
        }

        if linea and linea.attachment_id:  # Update if linea and attachment exists.
            linea.attachment_id.write(vals)
            return linea.attachment_id
        else:
            attachment_id = request.env['ir.attachment'].sudo().create(vals)
            return attachment_id


class ChildReportController(http.Controller):

    @http.route(['/my/children/<int:child_id>/download_report/<string:model_name>/<int:informe_id>'], type='http', auth="user", website=True)
    def download_report(self, child_id, model_name, informe_id, **kw):
        try:
            from odoo import SUPERUSER_ID
            # Usar SUPERUSER_ID para todo el entorno
            env = request.env(user=SUPERUSER_ID, su=True)
            informe_model = env[model_name]
            informe = informe_model.browse(informe_id)
            report_name = informe._get_report_name()

            if model_name in [
                'conectu_ninos.seg_sonadores0',
                'conectu_ninos.seg_sonadores4',
                'conectu_ninos.seg_sonadores7',
                'conectu_ninos.seg_exploradores',
                'conectu_ninos.seg_caminadores',
                'conectu_ninos.seg_aventureros',
                'conectu_ninos.seg_investigadores',
                'conectu_ninos.seg_ninos1224',
                'conectu_ninos.seg_ninos0203',
                'conectu_ninos.seg_ninos0304',
                'conectu_ninos.seg_ninos0405',

            ]:

                # Datos del informe
                df = pd.DataFrame(dict(
                    r=[
                        informe.prom_cognitiva, informe.prom_comunicativa, informe.prom_socioafectiva, informe.prom_corporal,
                        informe.prom_creativa
                    ],
                    theta=['Cognitiva', 'Comunicativa',
                        'Socio-afectiva', 'Corporal', 'Creativa']
                ))

                categories = ['Cognitiva', 'Comunicativa',
                            'Socio-afectiva', 'Corporal', 'Creativa']

                N = len(categories)
                values = df['r'].values.tolist()
                # Cerrar el gráfico al agregar el primer valor al final
                values += values[:1]

                angles = [n / float(N) * 2 * pi for n in range(N)]
                # Cerrar el gráfico al agregar el primer ángulo al final
                angles += angles[:1]

                # Inicializar el gráfico polar
                fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))

                plt.xticks(angles[:-1], categories, color='grey', size=14)
                ax.set_rlabel_position(0)
                plt.yticks([10, 20, 30], ["10", "20", "30"], color="grey", size=14)
                plt.ylim(0, 40)

                # Graficar los datos
                ax.plot(angles, values, linewidth=1, linestyle='solid')
                ax.fill(angles, values, 'b', alpha=0.2)

                # Convertir el gráfico en Base64
                buffer = BytesIO()
                plt.savefig(buffer, format='png')
                plt.close(fig)  # Cerrar el gráfico para liberar memoria
                buffer.seek(0)
                img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                buffer.close()

                # Desactivar is_frontend temporalmente para evitar que el renderizador web pierda el sudo()
                original_is_frontend = getattr(request, 'is_frontend', False)
                try:
                    request.is_frontend = False
                    # Renderizar el PDF
                    pdf, _ = report_name._render_qweb_pdf([informe_id], data={
                        'graph': img_base64
                    })
                finally:
                    request.is_frontend = original_is_frontend

                pdfhttpheaders = [('Content-Type', 'application/pdf'),
                              ('Content-Length', len(pdf))]
                return request.make_response(pdf, headers=pdfhttpheaders)

            # Desactivar is_frontend temporalmente
            original_is_frontend = getattr(request, 'is_frontend', False)
            try:
                request.is_frontend = False
                # Renderizar el PDF
                pdf, _ = report_name._render_qweb_pdf([informe_id])
            finally:
                request.is_frontend = original_is_frontend

            pdfhttpheaders = [('Content-Type', 'application/pdf'),
                              ('Content-Length', len(pdf))]
            return request.make_response(pdf, headers=pdfhttpheaders)
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            return request.make_response(
                "Error details:\n" + str(e) + "\n\nTraceback:\n" + error_trace,
                headers=[('Content-Type', 'text/plain')]
            )

from odoo import http
from odoo.http import request

from odoo import http
from odoo.http import request

class ConectuNinosPortal(http.Controller):

    @http.route('/my/invoices', type='http', auth='user', website=True)
    def my_invoices(self, **kwargs):
        user = request.env.user
        partner = user.partner_id

        # Obtener los niños relacionados con el usuario
        ninos = request.env['conectu_ninos.children'].sudo().search([ 
            '|', ('familiar1', '=', partner.id), 
            ('familiar2', '=', partner.id)
        ])
        
        meses = {
            1: "Enero",
            2: "Febrero",
            3: "Marzo",
            4: "Abril",
            5: "Mayo",
            6: "Junio",
            7: "Julio",
            8: "Agosto",
            9: "Septiembre",
            10: "Octubre",
            11: "Noviembre",
            12: "Diciembre"
        }


        ninos_data = []
        for nino in ninos:
            # Recolectamos los datos del niño
            ninos_data.append({
                'nombre_nino': nino.nombre_completo,
                'jornada': nino.jornada,
                'referido': nino.referido,
                'almuerzo': nino.almuerzo,
                'responsable_pago': nino.responsable_pago,
                'codigo_responsable': nino.codigo_responsable,

                # Tarifas anuales
                'tarifa_anual': [
                    {
                        'year': tarifa.year,
                        'total': "{:,.0f}".format(tarifa.total).replace(',', '.'),
                        'jornada': tarifa.jornada,
                        'detalles': [
                            {
                                'tarifa_id': detalle.tarifa_id.name,
                                'total': "{:,.0f}".format(detalle.total).replace(',', '.'),
                                'pagado': "Pagado" if detalle.pagado else "Pendiente"
                            } for detalle in tarifa.detalle_ids
                        ],
                        'sumatoria_detalles': "{:,.0f}".format(sum(detalle.total for detalle in tarifa.detalle_ids)).replace(',', '.')  # Suma de los detalles
                    } for tarifa in nino.tarifa_detalle_anio_ids
                ],

                # Tarifas mensuales
                'tarifa_mensual': [
                    {
                        'year': tarifa.year,
                        'month': meses[int(tarifa.month)],
                        'adicional_asistencia': tarifa.adicional_asistencia,
                        'total': "{:,.0f}".format(tarifa.total).replace(',', '.'),
                        'jornada': tarifa.jornada,
                        'detalles': [
                            {
                                'tarifa_id': detalle.tarifa_id.name,
                                'total': "{:,.0f}".format(detalle.total).replace(',', '.'),
                                'pagado': "Pagado" if detalle.pagado else "Pendiente"
                            } for detalle in tarifa.detalle_ids
                        ],
                        'sumatoria_detalles': "{:,.0f}".format(sum(detalle.total for detalle in tarifa.detalle_ids)).replace(',', '.')  # Suma de los detalles
                    } for tarifa in nino.tarifa_detalle__mes_ids
                ]
            })

        return request.render('conectu_ninos_portal.invoices_template', {
            'ninos': ninos_data
        })

