{
    "name": "Stock Truper Sync",
    "version": "1.0",
    "category": "Stock",
    "summary": "Sincronización de stock con Truper",
    "description": """
        Módulo para sincronizar el stock de productos con Truper.
    """,
    "depends": [
        "base",
        "stock",
        "sale",
        "product"
    ],
    "data": [
        "security/ir.model.access.csv",
        "view/view_form_company.xml",
        "view/view_sale_order_line.xml",
        "wizard/wizard_stock.xml",
    ],
    "installable": True,
    "auto_install": False
}