# Copyright (C) 2025 - ATSTi
# License AGPL-3 - See https://www.gnu.org/licenses/agpl

{
    'name': 'Conta Analitica - Pagar/Receber',
    'version': '16.0.1.0.0',
    'category': 'Accounting',
    'license': 'AGPL-3',
    'summary': "Conta Analitica nas contas a pagar e a receber",
    'description': """
Extensão de Dois Modulos para complementar a visualzição das contas
    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Carlos R. Silveira, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    "depends": [
        "payment_installment",
        "payment_account_move_line",
    ],
    "data": [
        "views/account_move_line_views.xml",
        "views/payment_installment.xml",
    ],
    "installable": True,
    "auto_install": False,
}

