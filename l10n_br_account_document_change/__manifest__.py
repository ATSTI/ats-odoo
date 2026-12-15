# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Variação do Documento Fiscal (NFe)',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Ajustes na visualização do Documento Fiscal',
    'description': """
Duplicada da Fatura adicionado no documento'
============================================
Este módulo aplica ajustes na view de Documento Fiscal do Odoo Brasil:
    - Substitui o botão "Voltar p/ Em Digitação" por dois botões (um para voltar p/ digitação e outro para voltar p/ fatura);
    - Torna campos do documento somente leitura quando o estado do e-Doc é diferente de "em digitação";
    - Melhora a segurança de edição do documento fiscal.    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Otavio Andretta, Mauricio Silveira, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_fiscal',
        'l10n_br_account',
    ],
    'data': [
        'views/document_view.xml',
        'views/account_invoice_view.xml',
    ],
    'installable': True,
    'application': False,
}