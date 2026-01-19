from odoo import models, fields, api

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    def action_open_wizard(self):
        self.ensure_one()
        # Retornamos la acción para abrir el wizard pasando el producto actual
        return {
            'name': 'Consultar Stock Truper',
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.stock',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_product_id': self.product_id.id,
            }
        }