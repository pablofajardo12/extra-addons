# -*- coding: utf-8 -*-
from datetime import date
def migrate(cr, version):
    if not version:
        return
    cr.execute("""
        SELECT id, mes FROM conectu_centros_tertulias
        WHERE fecha IS NULL AND mes IS NOT NULL
    """)
    tertulias = cr.fetchall()
    current_year = date.today().year
    month_mapping = {
        'Enero': 1, 'Febrero': 2, 'Marzo': 3, 'Abril': 4, 'Mayo': 5, 'Junio': 6,
        'Julio': 7, 'Agosto': 8, 'Septiembre': 9, 'Octubre': 10, 'Noviembre': 11, 'Diciembre': 12
    }
    for tertulia_id, mes in tertulias:
        if mes in month_mapping:
            nueva_fecha = date(current_year, month_mapping[mes], 1)
            cr.execute("""
                UPDATE conectu_centros_tertulias
                SET fecha = %s
                WHERE id = %s
            """, (nueva_fecha, tertulia_id))