{
    "name": "POS Frontend Orders Management",
    "summary": "Manage old POS Orders from the frontend",
    "version": "16.0.1.0.2",
    "category": "Point of Sale",
    "author": "GRAP, Tecnativa, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/pos",
    "development_status": "Alpha",
    "license": "AGPL-3",
    "depends": [
        "point_of_sale",
        "pos_order_return",
    ],
    "data": [
        "views/view_pos_config.xml",
    ],
    "assets": {
        "point_of_sale.assets": [
            "pos_order_mgmt/static/src/js/CopyOrderButton.js",
            "pos_order_mgmt/static/src/js/SearchOrdersButton.js",
            "pos_order_mgmt/static/src/js/TicketScreen.js",
            "pos_order_mgmt/static/src/xml/Chrome.xml",
            "pos_order_mgmt/static/src/xml/TicketScreen.xml",
            "pos_order_mgmt/static/src/xml/SearchOrdersButton.xml",
            "pos_order_mgmt/static/src/xml/CopyOrderButton.xml",
        ],
    },
    "application": False,
    "installable": True,
}