# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Cadastro de Parceiro simplificado',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Simplificação da visualização de Parceiro',
    'description': """
Simplificação da visualização de Parceiro
=========================================

    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Otavio Andretta, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_zip',
        'l10n_br_fiscal',
        'l10n_br_account',
        'account_payment_partner'
    ],
    'data': [
        'views/partner_view.xml',
    ],
    'installable': True,
    'application': False,
}

