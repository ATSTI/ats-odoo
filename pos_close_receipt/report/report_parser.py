from odoo import api, models

from ..models.pos_session import br_money


class ReportPosSessionClose(models.AbstractModel):
    _name = 'report.pos_close_receipt.report_pos_session_close'
    _description = 'Recibo de Fechamento de Caixa (PDV)'

    @api.model
    def _get_report_values(self, docids, data=None):
        data = data or {}

        if not docids and data.get('session_id'):
            docids = [int(data['session_id'])]

        sessions = self.env['pos.session'].sudo().browse(docids)
        counted_cash = data.get('counted_cash')

        return {
            'doc_ids': sessions.ids,
            'doc_model': 'pos.session',
            'docs': sessions,
            'data': data,
            'receipt': {
                session.id: session._get_close_receipt_data(counted_cash)
                for session in sessions
            },
            'fmt': br_money,
        }