odoo.define('conectu_ninos.button', function (require){
   "use strict";

   var core = require('web.core');

   var ListController = require('web.ListController');

   var rpc = require('web.rpc');

    ListController.include({

       renderButtons: function($node)

       {

           this._super.apply(this, arguments);

               if (this.$buttons)

               {

                   let import_button = this.$buttons.find('.crear_cierre');

                   import_button && import_button.click(this.proxy('import_button')) ;

               }

       },


       import_button: function (e)

       {
            var date = new Date();
            var self = this;
            self.activeProjectIds = this.initialState.context.active_ids;
            var now = String(date.getFullYear() + '-' + String(date.getMonth() + 1).padStart(2, '0') + '-' + String(date.getDate()).padStart(2, '0'));


            rpc.query({
                model: 'conectu_ninos.children',
                method: 'search_read',
                kwargs: {
                    domain: [['id', '=', self.activeProjectIds[0]]],
                    fields: ['id', 'school_id', 'grupo_id', 'maestro1', 'maestro2', 'periodo', 'edad_string'],
                    }
            }).then(function(result){
                var edad = result[0]['edad_string'];
                var centro = result[0]['school_id'][0];
                var grupo = result[0]['grupo_id'][0];
                var maestro1 = result[0]['maestro1'][0];
                if (result[0]['maestro2'] === false){
                    var maestro2 = null
                } else {var maestro2 = result[0]['maestro2'][0]};

                console.log(result, edad)

                self.do_action({

               type: "ir.actions.act_window",

               name: "Cierre de alerta",

               res_model: "conectu_ninos.alertas",

               context: {'active_id': self.activeProjectIds && self.activeProjectIds[0], 'active_model': "conectu_ninos.alertas", 'default_fecha_cierre': now, 'default_nino_alerta_id': self.activeProjectIds[0], 'default_estado_alerta': 'Cerrado', 'default_edad': edad, 'default_maestro1': maestro1, 'default_maestro2': maestro2, 'default_centro_id': centro, 'default_grupo_id': grupo},

               views: [[false,'form']],

               target: 'current',

               view_mode : 'form',

               flags: {'form': {'action_buttons': true, 'options': {'mode': 'edit'}}}

               });
               return { 'type': 'ir.actions.client','tag': 'reload', }
            });
            console.log('primero')




       }

   });

});