# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See https://www.gnu.org/licenses/agpl

{
    'name': 'Desconto de Boletos Bancários',
    'version': '16.0.1.0.0',
    'category': 'Accounting',
    'license': 'AGPL-3',
    'summary': "Desconto aplicado aos boletos bancários a partir do método de pagamento",
    'description': """
Desconto em Boletos Bancários
=============================
Este Módulo permite aplicar desconto a partir do método
de pagamento.
Implementação de Crons para gerar faturas a partir de Contratos

    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Carlos R. Silveira, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    "depends": [
        "account",
        "contract",
        "l10n_br_account_payment_brcobranca",
        "l10n_br_account_payment_order",
    ],
    "data": [
        "views/payment_term_view.xml",
    ],
    "installable": True,
    "auto_install": False,
}

