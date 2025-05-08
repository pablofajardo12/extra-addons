from odoo import models, fields, api
import base64


class GalleryForm(models.Model):
    _name = 'gallery.form'
    _description = 'Formulario Galería'

    name = fields.Char(string='Nombre', required=True)
    description = fields.Text(string='Descripción')
    groups = fields.Many2many(
        'conectu_centros.grupos',  # Cambiado a 'conectu_centros.grupos'
        string='Grupos',
        help='Selecciona los grupos asociados'
    )
    image = fields.Image(string='Imagen')
    
    def _children_domain(self):
        return [
            '|', '|',
            ('familiar1', '=', self.env.user.partner_id.id),
            ('familiar2', '=', self.env.user.partner_id.id),
            ('message_partner_ids', 'child_of',
            [self.env.user.partner_id.id]),
        ]


    @api.model
    def get_filtered_gallery(self, page=1, per_page=10):
    
        """ Filtra las imágenes por los grupos a los que pertenecen los niños asociados al usuario actual. """
        
        # Obtener los niños del usuario actual
        domain = self._children_domain()
        children = self.env['conectu_ninos.children'].search(domain)

        # Obtener los grupos a los que pertenecen esos niños
        grupos = children.mapped('grupo_id')

        # Si no hay grupos, devolver un dominio que no encuentre resultados
        domain_images = [('groups', 'in', grupos.ids)] if grupos else [('id', '=', False)]
        
        # Obtener los registros de la galería con paginación
        gallery_records = self.search(domain_images, limit=per_page, offset=(page - 1) * per_page)

        # Contar total de registros filtrados correctamente
        total_records = self.search_count(domain_images)
        total_pages = (total_records + per_page - 1) // per_page

        # Construir los datos de la galería
        gallery_data = []
        for record in gallery_records:
            gallery_data.append({
                'name': record.name,
                'description': record.description,
                'image': record.image,
                'group_ids': record.groups.ids  # Devuelve los IDs de los grupos
            })

        return {
            'gallery_data': gallery_data,
            'current_page': page,
            'total_pages': total_pages,
        }
    
