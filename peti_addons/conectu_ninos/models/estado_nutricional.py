from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EstadoNutricional(models.Model):
    _name = "estado.nutricional"
    _description = "Estado nutricional"

    nino_id = fields.Many2one("conectu_ninos.children")
    fecha = fields.Date("Fecha")
    edad = fields.Char("Edad", compute="_compute_edad")
    peso = fields.Char("Peso")
    talla = fields.Char("Talla")
    resultado = fields.Char("Resultado")

    def _compute_edad(self):
        for rec in self:
            edad = ''
            if rec.fecha:
                edad = rec.nino_id.calcularEdad(rec.fecha)
            rec.edad = edad
