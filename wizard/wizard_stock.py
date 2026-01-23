from odoo import models, fields, api
from odoo.exceptions import UserError

class WizardStock(models.TransientModel):
    _name = 'wizard.stock'
    _description = 'Wizard para consultar stock en Truper'

    product_id = fields.Many2one(
        comodel_name='product.product',
        string='Producto',
        required=True,
        default=lambda self: self.env.context.get('active_id')    
    )
    # Usaremos la referencia interna del producto (default_code) para buscar en Truper
    default_code = fields.Char(related='product_id.default_code', string="Código de Referencia")
    html_info = fields.Html(string='Información de Stock', readonly=True, compute='action_consultar')

    def action_consultar(self):
        self.ensure_one()
        if not self.default_code:
            raise UserError("El producto seleccionado no tiene una Referencia Interna definida.")

        # Obtener la compañía actual para usar el método de Selenium
        company = self.env.company
        
        # Llamamos al método que definimos en res.company
        # Pasamos el default_code como valor_busqueda
        stock_encontrado = company.conection(valor_busqueda=self.default_code)
        stock_fisico = self.product_id.qty_available
        # Construimos un mensaje HTML amigable para el usuario
        self.html_info = f"""
        <div style="padding: 10px;">
            <div style="display: flex; justify-content: space-between; gap: 20px;">

                <!-- Columna Truper -->
                <div style="flex: 1; text-align: center; border-right: 1px solid #ddd;">
                    <h3 style="color: #008784;">Stock en Truper</h3>
                    <p style="font-size: 26px; font-weight: bold;">{stock_encontrado}</p>
                    <p style="font-size: 13px;">Producto: {self.product_id.display_name}</p>
                    <p style="font-size: 11px; color: #666;">
                        Sincronizado el: {fields.Datetime.now()}
                    </p>
                </div>

                <!-- Columna FDCCORP -->
                <div style="flex: 1; text-align: center;">
                    <h3 style="color: #008784;">Stock en FDCCORP</h3>
                    <p style="font-size: 26px; font-weight: bold;">{stock_fisico}</p>
                </div>

            </div>
        </div>
        """
        
        # Retornamos el mismo wizard para que la ventana permanezca abierta y muestre el HTML
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.stock',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'new',
        }