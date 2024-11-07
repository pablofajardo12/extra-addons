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
    'version': '17.0.0.1',
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'depends': ['portal', 'conectu_ninos', 'l10n_co_dian_data'],
    "data": [
        "views/conectu_ninos_children_views.xml",
        "views/portal_templates.xml",
    ],
    'demo': [
    ],
    'assets': {
        'web.assets_frontend': [
            '/conectu_ninos_portal/static/src/js/upload_document.js', 
        ],
    }
}
