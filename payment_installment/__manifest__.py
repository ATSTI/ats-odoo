# Copyright (C) 2026 - ATSTi
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

{
    'name': 'Parcelamento de Faturas',
    'version': '1.0',
    'category': 'Accounting',
    'license': 'AGPL-3',
    'summary': 'Adiciona o parcelamento de faturas',
    'description': """
Adiciona o parcelamento de faturas
==================================
    Permite criar parcelas em faturas de clientes e fornecedores
    informando o número de parcela, dia da parcela, e valor de entrada se necessário,
    e opção para editar as parcelas conforme necessidade.
    Permite colocar forma de pagamento diferenciada para cada parcela.
    """,
    'author': 'ATSTi Soluções',
    'maintainer': 'Carlos R. Silveira, Mauricio-ATS, ATSTi',
    'website': 'https://github.com/ATSTI/ats-odoo',
    'depends': [
        'account_payment_mode',
        'account',
        'account_payment_order',
        'account_due_list',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/payment_installment.xml',
    ],
    'installable': True,
    'application': False,
}

