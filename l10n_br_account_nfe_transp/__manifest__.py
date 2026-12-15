# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'NFe Transportadora/Volumes',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Dados Transportadora/Veiculo e Volumes adicionando pela fatura',
    'description': """
Dados Transportadora/Veiculo e Volumes adicionando pela fatura
==============================================================

    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Mauricio  Silveira, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_nfe',
        'l10n_br_account',
        'l10n_br_delivery_nfe',
    ],
    'data': [
        'views/nfe_document_view.xml',
        'views/account_invoice_view.xml',
    ],
    'installable': True,
    'application': False,
}

