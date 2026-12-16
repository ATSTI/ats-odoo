# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Consulta CNPJ/CPF com IE',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Adiciona o Retorno da Inscrição Estadual na Consulta',
    'description': """
Adiciona o Retorno da Inscrição Estadual na Consulta
============================================================================================================
    Extensão do l10n_br_cnpj_search para retorna a IE
    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Carlos Silveira, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_base',
    ],
    'data': [
        'views/res_partner_view.xml',
    ],
    'installable': True,
    'application': False,
}