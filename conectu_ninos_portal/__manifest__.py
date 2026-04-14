# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

{
    'name': 'Conectu Ninos Portal',
    'summary': """Conectu Ninos Portal""",
    'description': """
        Conectu Ninos Portal
    """,
    'author': 'Nimbutech',
    'website': 'https://www.nimbutech.com',
    'category': 'productivity',
    'version': '14.0.0.2',
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'depends': [
        'web',
        'website',
        'portal',
        'conectu_ninos',
        'l10n_co_dian_data',
        'web_widget_plotly_chart',
        'base',
        'hr',
        'nbt_website_calendar',
        'conectu_centros'
    ],
    "data": [
        "security/ir.model.access.csv",
        'views/assets.xml',
        "views/conectu_ninos_children_views.xml",
        "views/portal_templates.xml",
        "views/conectu_ninos_seg_aventureros.xml",
        "views/conectu_ninos_seg_caminadores.xml",
        "views/conectu_ninos_seg_exploradores.xml",
        "views/conectu_ninos_seg_investigadores.xml",
        "views/conectu_ninos_seg_sonadores.xml",
        "views/conectu_ninos_seg_sonadores4.xml",
        "views/conectu_ninos_seg_sonadores7.xml",
        "views/conectu_ninos_seg_ninos1224.xml",
        "views/conectu_ninos_seg_ninos0203.xml",
        "views/conectu_ninos_seg_ninos0304.xml",
        "views/conectu_ninos_seg_ninos0405.xml",
        "reports/report_templates.xml",
        "views/portal_children.xml",
        "views/portal_events.xml",
        "views/portal_teachers.xml",
        "views/conectu_ninos_gallery_form_view.xml",
        "views/portal_invoices.xml",
        "wizard/create_partner_wizard_views.xml",
    ],
    'demo': [
    ],
    'assets': {
        'web.assets_frontend': [
            '/conectu_ninos_portal/static/src/js/upload_document.js',
        ],
    },
    'qweb': [
        "static/src/xml/accordion_item.xml"
    ]
}
