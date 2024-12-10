from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError, MissingError
from collections import OrderedDict


class CustomerPortalExtended(CustomerPortal):

    def _teachers_domain(self):
        """
        Devuelve un dominio que filtra los maestros de los niños a cargo del usuario.
        """
        ninos_domain = [
            '|',
            '|',
            ('familiar1', '=', request.env.user.partner_id.id),
            ('familiar2', '=', request.env.user.partner_id.id),
            ('message_partner_ids', 'child_of',
             [request.env.user.partner_id.id]),
        ]
        ninos = request.env['conectu_ninos.children'].sudo().search(
            ninos_domain)
        maestros = ninos.mapped('maestro1') | ninos.mapped('maestro2')

        return [
            ('id', 'in', maestros.ids),
            ('active', 'in', [True, False]),
        ]

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if 'teachers_count' in counters:
            values['teachers_count'] = request.env['hr.employee'].sudo().search_count(self._teachers_domain()) \
                if request.env['hr.employee'].check_access_rights('read', raise_exception=False) else 0
        return values

    @http.route(['/my/teachers', '/my/teachers/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_teachers(self, page=1, sortby=None, filterby=None, search=None, search_in='name', **kw):
        values = self._prepare_portal_layout_values()
        Teachers = request.env['hr.employee']

        searchbar_sortings = {
            'name': {'label': _('Name'), 'order': 'name'},
            # Añade otros criterios de ordenación si es necesario
        }

        searchbar_filters = {
            'all': {'label': _('All'), 'domain': []},
            # Añade otros filtros si es necesario
        }

        # Define el orden predeterminado
        if not sortby:
            sortby = 'name'
        order = searchbar_sortings[sortby]['order']

        # Define el filtro predeterminado
        if not filterby:
            filterby = 'all'

        domain = self._teachers_domain()

        # Cuenta los maestros según el dominio
        teachers_count = request.env['hr.employee'].sudo().search_count(domain)

        # Configura el pager con límite y desplazamiento
        pager = portal_pager(
            url="/my/teachers",
            url_args={'sortby': sortby, 'filterby': filterby,
                      'search': search, 'search_in': search_in},
            total=teachers_count,
            page=page,
            step=self._items_per_page
        )

        # Busca los maestros aplicando límite y desplazamiento
        teachers = Teachers.sudo().search(
            domain,
            offset=pager['offset'],
            order=order
        )

        request.session['my_teachers_history'] = teachers.ids[:100]

        values.update({
            'teachers': teachers,
            'page_name': 'teachers',
            'pager': pager,
            'default_url': '/my/teachers',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
            'searchbar_filters': OrderedDict(sorted(searchbar_filters.items())),
            'filterby': filterby,
            'searchbar_inputs': {},
            'search_in': search_in,
            'search': search,
        })
        return request.render("conectu_ninos_portal.portal_my_teachers", values)

    def _teachers_get_page_view_values(self, teacher, access_token, **kwargs):
        values = {
            'page_name': 'teacher',
            'teacher': teacher,
        }

        return self._get_page_view_values(teacher, access_token, values, 'my_teachers_history', False, **kwargs)

    @http.route(['/my/teachers/<int:teacher_id>'], type='http', auth="user", website=True)
    def portal_my_teacher_details(self, teacher_id=None, access_token=None, **kw):

        # Obtener el dominio de maestros permitidos
        domain = self._teachers_domain()
        domain += [('id', '=', teacher_id)]

        # Buscar el maestro con sudo() y aplicar el dominio
        teacher = request.env['hr.employee'].sudo().search(domain, limit=1)

        if not teacher:
            # Si el maestro no está en el dominio permitido, redirigir o mostrar error
            return request.redirect('/my')

        # Preparar los valores para la vista
        values = self._teachers_get_page_view_values(
            teacher, access_token, **kw)

        return request.render("conectu_ninos_portal.portal_my_teachers_details", values)
