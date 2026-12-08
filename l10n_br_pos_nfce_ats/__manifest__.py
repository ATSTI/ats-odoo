# Copyright 2022 KMEE
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "L10n Br Pos Nfce",
    "summary": """
        NFC-E no Ponto de Venda 
        Objetivo: Gerar as faturas carregado informações fiscais.
          Para permitir a emissao da NFe pelas vendas do POS
    """,
    "version": "16.0.0.0.0",
    "license": "AGPL-3",
    "author": "Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/l10n-brazil",
    "development_status": "Alpha",
    "maintainers": [],
    "depends": [
        'point_of_sale',
        "l10n_br_account_nfe",
    ],
    "data": [
    ],
    "demo": [
    ],
    "qweb": [
    ],
    "installable": True,
}
