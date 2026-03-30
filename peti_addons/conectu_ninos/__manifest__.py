# -*- coding: utf-8 -*-
{
    'name': "ConecTU Niños",
    'version': '0.1',
    'summary': 'Sistema de Información aeioTU',
    'sequence': 0,
    'description': """ Modulo de Registro y seguimiento del desarrollo educativo de los niños en los centros aeioTU """,
    'category': 'Services',
    'author': "aeioTU",
    'maintainer': 'aeioTU',
    'website': "http://www.aeiotu.com",
    'license': 'AGPL-3',

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'hr', 'conectu_centros', 'base_address_city'],

    # always loaded
    'data': [
        'security/ir_model_access.xml',
        'views/templates.xml',
        'views/view_seg_sonadores0.xml',
        'views/view_seg_sonadores4.xml',
        'views/view_seg_sonadores7.xml',
        'views/view_seg_Ninos12_24.xml',
        'views/view_seg_Ninos02_03.xml',
        'views/view_seg_Ninos03_04.xml',
        'views/view_seg_Ninos04_05.xml',
        'views/view_seg_caminadores.xml',
        'views/view_seg_exploradores.xml',
        'views/view_seg_aventureros.xml',
        'views/view_seg_investigadores.xml',
        'views/view_seg_madres.xml',
        'reports/ninos.xml',
        'reports/avances.xml',
        'reports/inf_sonadores0.xml',
        'reports/inf_sonadores4.xml',
        'reports/inf_sonadores7.xml',
        'reports/inf_exploradores.xml',
        'reports/inf_caminadores.xml',
        'reports/inf_ninos1224.xml',
        'reports/inf_ninos0203.xml',
        'reports/inf_ninos0304.xml',
        'reports/inf_ninos0405.xml',
        'reports/inf_investigadores.xml',
        'reports/inf_aventureros.xml',
        'reports/inf_madres.xml',
        'reports/alertas.xml',
        'data/data.xml',
        'data/sisben_data.xml',
        'data/documentos.xml',
        'data/vulnerabilidad_familia.xml',
        'views/views.xml',
        'views/view_asistencia.xml',
        'security/ir.model.access.csv',
        'views/custom_button.xml',
        'wizard/informe_asistencia.xml',
        'wizard/cargue_asistencia.xml', 
        'views/menu_informes_asistencia.xml'
    ],
    # only loaded in demonstration mode
    """ 'demo': [
        'demo/demo.xml',
    ], """
    'qweb': [
        'static/src/xml/qweb.xml',
    ]
}
