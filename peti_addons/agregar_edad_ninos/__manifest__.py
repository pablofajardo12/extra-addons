# -*- coding: utf-8 -*-
{
    'name': "Modulo transitorio",

    'summary': """
        Permite agregar el campo edad_string para el model children""",

    'description': """
         Permite agregar el campo edad_string para el model children
    """,

    'author': "PETI Soluciones Productivas",
    'website': "http://www.peti.com.co",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['conectu_ninos'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        #'views/views.xml',
    ],

}
