{
    'name': 'PDV - Recibo de Fechamento de Caixa',
    'version': '16.0.1.0.0',
    'summary': 'Recibo (cupom 80mm) de fechamento de caixa para a sessão do PDV',
    'category': 'Point of Sale',
    'depends': ['point_of_sale'],
    'data': [
        'report/report.xml',
        'report/report_template.xml',
        'views/pos_session_views.xml',
    ],

    'assets': {
        'point_of_sale.assets': [
            'pos_close_receipt/static/src/js/ClosePosPopup.js',
            'pos_close_receipt/static/src/xml/ClosePos.xml',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}