# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Linhas da Fatura simplificada',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Simplificação da visualização das Linhas da Fatura',
    'description': """
Simplificação da visualização das Linhas da Fatura
==================================================

    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Mauricio  Silveira, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_fiscal',
        'l10n_br_account',
    ],
    'data': [
        'views/account_invoice_view.xml',
        'views/account_move_live_form.xml',
        'views/fiscal_views.xml'
    ],
    'installable': True,
    'application': False,
}

