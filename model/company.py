from odoo import models, fields
from odoo.exceptions import UserError
from . import update_stock
import logging
_logger = logging.getLogger(__name__)


class Company(models.Model):
    _inherit = "res.company"

    url_web = fields.Char(string="URL de la página web")
    user_web = fields.Char(string="Usuario de la página web")
    password_web = fields.Char(string="Contraseña de la página web")

    def conection(self, valor_busqueda):
        self.ensure_one()

        if not all([self.url_web, self.user_web, self.password_web]):
            raise UserError("Debe configurar URL, usuario y contraseña")

        try:
            stock = update_stock.get_truper_stock(
                self.url_web,
                self.user_web,
                self.password_web,
                valor_busqueda,
            )
            return stock

        except Exception as e:
            _logger.exception("Error Selenium")
            raise UserError(str(e))
