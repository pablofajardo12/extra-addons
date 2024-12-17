# -*- coding: utf-8 -*-
# Copyright 2024 Nimbutech

{
    'name': 'Conectu Ninos Mass Mailing',
    'summary': """Conectu Ninos Mass Mailing""",
    'description': """
        Envio de correos masivos a los padres de familia de los niños registrados en el sistema
    """,
    'author': 'Nimbutech',
    'website': 'https://www.nimbutech.com',
    'category': 'productivity',
    'version': '17.0.0.1',
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
    'depends': ['mail', 'conectu_ninos', 'conectu_ninos_portal'],
    "data": [
        "security/ir.model.access.csv",
        "views/assets.xml",
        "wizard/conectu_ninos_mass_mail_views.xml",
        "views/conectu_ninos_menus.xml",
        "views/portal_messages.xml",
    ],
    'demo': [
    ],
    'assets': {
    },
    'qweb': [
    ]
}
