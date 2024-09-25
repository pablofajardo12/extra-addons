# -*- coding: utf-8 -*-
import math
from datetime import datetime

from odoo import models, fields, api


class Children(models.Model):
    _inherit = 'conectu_ninos.children'

    edad_string = fields.Char(string='Edad', readonly=True,
                                     compute='_compute_student_age')

    def calcularEdad(self):
        fecha_nacimiento = self.nacimiento_fecha
        fecha_actual = datetime.date.today()
        meses_edad = fecha_actual - fecha_nacimiento
        meses, años = math.modf(meses_edad.days / 365)
        edad = str(int(años)) + " Años y " + str(int(meses * 10)) + " Meses"
        return edad
