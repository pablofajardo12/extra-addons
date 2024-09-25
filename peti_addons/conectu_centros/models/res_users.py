# See LICENSE file for full copyright and licensing details.

from odoo import api, models, fields


class ResUsers(models.Model):
    _inherit = "res.users"

    grupo_id = fields.Many2many('conectu_centros.grupos', column1='user_id', column2='grupo_id', string='Grupos asignados')

    @api.onchange('company_ids')
    def _onchange_company_ids(self):
        companies = self.company_ids.ids
        centros = self.env['conectu_centros.school'].search([('company_id', 'in', companies)]).ids
        grupos = self.env['conectu_centros.grupos'].search([('centro_gru_id', 'in', centros)]).ids
        domain = "[('id', 'in'," + str(grupos) + ")]"
        return {'domain': {'grupo_id': domain}}

    # @api.model
    # def create(self, vals):
    #     """Inherit Method to create user of group teacher or parent."""
    #     vals.update({'employee_ids': False})
    #     user_rec = super(ResUsers, self).create(vals)
    #     if self._context.get('teacher_create', False):
    #         teacher_grp_id = self.env.ref('school.group_school_teacher')
    #         user_base_grp = self.env.ref('base.group_user')
    #         contact_create = self.env.ref('base.group_partner_manager')
    #         teacher_group_ids = [user_base_grp.id, teacher_grp_id.id,
    #                              contact_create.id]
    #         user_rec.write({'groups_id': [(6, 0, teacher_group_ids)],
    #                         'company_id': self._context.get('school_id'),
    #                         'company_ids': [(4, self._context.get('school_id'))
    #                                         ]})
    #     return user_rec
