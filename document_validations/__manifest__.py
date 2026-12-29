# Copyright (C) 2025 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Validação Documento Fiscal',
    'version': '1.0',
    'category': 'Localisation',
    'license': 'AGPL-3',
    'sequence': 2,
    'summary': 'Mudanças nas Visualizações relacionadas ao Documento Fiscal e a Fatura & Validação de XML com erros expostos',
    'description': """
Mudanças nas Visualizações relacionadas ao Documento Fiscal e a Fatura & Validação de XML com erros expostos
============================================================================================================
    - Adiciona mensagem de validação campos obrigatórios do cliente na fatura
    - Clareza em algumas rejeiçoes de validação
    - Clareza no erro do Certificado Vencido
    - Botão de enviar e Visualizar PDF na tela da Fatura
    - Substitui o botão "Voltar p/ Em Digitação" pelo "Voltar p/ Fatura"
    - Torna campos do documento somente leitura quando o estado do e-Doc é diferente de "em digitação";
    - Melhora a segurança de edição do documento fiscal.
    - Simplificação da Visualização da Linha da Fatura
    - Informativo de homologação na Fatura e no Documento (view)
    - Ao alterar a operação fiscal na fatura, todas as linhas são atualizadas automaticamente;
    - Ao selecionar o cliente, a operação fiscal é definida de acordo com a posição fiscal configurada.
    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Carlos Silveira, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'l10n_br_fiscal',
        'l10n_br_account',
        'l10n_br_nfe',
        'l10n_br_fiscal_certificate',
    ],
    'data': [
        "views/account_invoice_view.xml",
        "views/document_view.xml",
    ],
    'installable': True,
    'application': False,
}