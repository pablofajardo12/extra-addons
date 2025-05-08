# -*- coding: utf-8 -*-
{
    'name': "ConecTU Centros",

    'summary': """Sistema de Información aeioTU""",
    'sequence': -100,
    'description': """
        Modulo de Registro de centros aeioTU
    """,

    'author': "aeioTU",
    'website': "http://www.aeiotu.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Tutorials',
    'version': '14.0.1.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr','account'],

    # always loaded
    'data': [
        'security/ir_model_access.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/view_inherit_hr_employee.xml',
        'views/view_inherit_hr_departament.xml',
        'security/ir.model.access.csv',
        'views/view_inherit_res_users.xml',
        'data/Conceptos_tarifas.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
