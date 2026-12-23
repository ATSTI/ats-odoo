# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Busca na Troca de Empresa',
    'version': '1.0',
    'category': 'Web',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Adiciona campo de busca no seletor de empresas',
    'description': """
Adiciona campo de busca no seletor de empresas
==============================================
    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'web',
    ],
    'data': [
        'views/assets.xml',
    ],
    'qweb': [
        'static/src/xml/switch_company_search.xml',
    ],
    'installable': True,
    'application': False,
}

