# -*- coding: utf-8 -*-
# from odoo import http


# class ConectuNinos(http.Controller):
#     @http.route('/conectu_ninos/conectu_ninos/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/conectu_ninos/conectu_ninos/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('conectu_ninos.listing', {
#             'root': '/conectu_ninos/conectu_ninos',
#             'objects': http.request.env['conectu_ninos.conectu_ninos'].search([]),
#         })

#     @http.route('/conectu_ninos/conectu_ninos/objects/<model("conectu_ninos.conectu_ninos"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('conectu_ninos.object', {
#             'object': obj
#         })
