# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Cadastro de produto simplificado',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Simplificação da visualização de Produto',
    'description': """
Simplificação da visualização de Produto
========================================

    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_fiscal',
        'product',
        'product_sequence',
        'product_multi_company'
    ],
    'data': [
        'views/product_view.xml',
    ],
    'installable': True,
    'application': False,
}

