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

    @api.model
    def get_filtered_gallery(self, page=1, per_page=10):
        # Filtros para la búsqueda (por ahora vacíos)
        domain = []

        # Obtener los registros de la galería con paginación
        gallery_records = self.search(domain, limit=per_page, offset=(page - 1) * per_page)
        total_records = self.search_count(domain)
        total_pages = (total_records + per_page - 1) // per_page

        gallery_data = []
        for record in gallery_records:
            gallery_data.append({
                'name': record.name,
                'description': record.description,
                'image': record.image,
                'group': record.groups
            })

        result = {
            'gallery_data': gallery_data,
            'current_page': page,
            'total_pages': total_pages,
        }
        return result
    
