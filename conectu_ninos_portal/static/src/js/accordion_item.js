odoo.define('conectu_ninos_portal.accordion_item', function (require) {
    "use strict";

    var Widget = require('web.Widget');
    var widgetRegistry = require('web.widget_registry');
    var core = require('web.core');
    var QWeb = core.qweb;
    var _t = core._t;

    const AccordionItem = Widget.extend({
        template: 'AccordionItem',
        xmlDependencies: ['/conectu_ninos_portal/static/src/xml/accordion_item.xml'],
        events: {
            'click .dimension-header': '_onClickHeader',
        },

        init: function (parent, record, node) {
            this._super(parent);

            this.record = record;
            this.data = record.data;
            this.title = 'Dimensiones';

            this.title = this.data.title;
            this.content = this.data.content;

            this.dimensions = {};
        },
        willStart: function () {
            const self = this;
            const rpcPromise = this._rpc({
                model: 'conectu_ninos.children',
                method: 'get_diagnostico_nino',
                args: [[this.data.nino_seg_id.id]],
                kwargs: {
                    res_model: this.record.model,
                    res_id: this.record.res_id,
                },
                context: this.record.context,
            }).then(function (result) {
                var dimensiones = Object.entries(result);
                self.dimensions = dimensiones.map(function (dimension) {
                    console.log(dimension);
                    return {
                        dimension: dimension[1].string,
                        ratings: dimension[1].indicadores, //valor
                    };
                });
            });
            // Retornar una promesa que se resuelve cuando la RPC y el willStart del padre terminan
            return Promise.all([rpcPromise, this._super.apply(this, arguments)]);
        },

        _onClickHeader: function (ev) {
            const $target = $(ev.currentTarget);
            const $content = $target.next('.dimension-content');

            $content.toggleClass('active');
        },

        start: function () {
            const self = this;
            this.$el.html(
                QWeb.render('AccordionItem', {
                    widget: self,
                })
            );
        }
    });


    widgetRegistry.add('accordion_item', AccordionItem);

    return AccordionItem;
})