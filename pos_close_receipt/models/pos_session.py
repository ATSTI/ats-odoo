from odoo import api, fields, models, _


def br_money(value):
    return '{:,.2f}'.format(value or 0.0).replace(',', 'X').replace('.', ',').replace('X', '.')


class PosSession(models.Model):
    _inherit = 'pos.session'

    close_receipt_html = fields.Html(
        string='Recibo de Fechamento',
        compute='_compute_close_receipt_html',
        sanitize=False,
    )

    def _compute_close_receipt_html(self):
        qweb = self.env['ir.qweb']
        for session in self:
            if not session.id:
                session.close_receipt_html = False
                continue
            session.close_receipt_html = qweb._render(
                'pos_close_receipt.pos_close_receipt_body',
                {
                    's': session,
                    'd': session._get_close_receipt_data(),
                    'fmt': br_money,
                },
            )

    def action_print_close_receipt(self):
        self.ensure_one()
        return self.env.ref('pos_close_receipt.action_report_pos_session_close').report_action(self)

    def _close_receipt_fmt_dt(self, dt):
        if not dt:
            return ''
        return fields.Datetime.context_timestamp(self, dt).strftime('%d/%m/%Y %H:%M:%S')

    def _close_receipt_classify_lines(self):
        """Separa os movimentos manuais do PDV (Cash In/Out) da sessão.

        Retorna (reforcos, sangrias). São as linhas de statement com
        payment_ref no padrão '<sessão>-in-<motivo>' / '<sessão>-out-<motivo>'.
        O resto (vendas em dinheiro lançadas no fechamento, diferenças de
        abertura/fechamento etc.) é ignorado: a diferença de abertura já está
        embutida em cash_register_balance_start.
        """
        self.ensure_one()
        prefix = (self.name or '') + '-'
        reforcos, sangrias = [], []
        for line in self.sudo().statement_line_ids.sorted('id'):
            ref = line.payment_ref or ''
            rest = ref[len(prefix):] if ref.startswith(prefix) else None
            if rest is not None and rest.startswith(('in-', 'out-')):
                item = {'name': ref, 'amount': abs(line.amount)}
                if line.amount >= 0:
                    reforcos.append(item)
                else:
                    sangrias.append(item)
        return reforcos, sangrias

    def _get_close_receipt_data(self, counted_cash=None):
        """Monta os dados do recibo.

        :param counted_cash: valor contado em dinheiro (vem do popup antes de fechar).
                             Se None e a sessão estiver fechada, usa cash_register_balance_end_real.
        """
        self.ensure_one()
        orders = self.order_ids.filtered(lambda o: o.state in ('paid', 'done', 'invoiced'))
        payments = orders.mapped('payment_ids')

        methods = []
        cash_payments = 0.0
        for pm in self.config_id.payment_method_ids:
            amount = sum(payments.filtered(lambda p: p.payment_method_id == pm).mapped('amount'))
            methods.append({'name': pm.name, 'amount': amount})
            if pm.is_cash_count:
                cash_payments += amount

        reforcos, sangrias = self._close_receipt_classify_lines()
        total_reforco = sum(r['amount'] for r in reforcos)
        total_sangria = sum(s['amount'] for s in sangrias)

        # No Odoo 16, cash_register_balance_start já é o valor contado na abertura
        # (inclui a diferença de abertura).
        opening = self.cash_register_balance_start or 0.0
        cash_expected = opening + cash_payments + total_reforco - total_sangria

        if counted_cash is None and self.state == 'closed':
            counted_cash = self.cash_register_balance_end_real
        counted = float(counted_cash) if counted_cash is not None else None

        if counted_cash is not None and self.state != 'closed':
            state_label = 'FECHANDO'
        else:
            state_label = {
                'opening_control': 'ABERTURA',
                'opened': 'ABERTO',
                'closing_control': 'FECHANDO',
                'closed': 'FECHADO',
            }.get(self.state, '')

        now = fields.Datetime.now()
        return {
            'print_dt': self._close_receipt_fmt_dt(now),
            'state_label': state_label,
            'state_dt': self._close_receipt_fmt_dt(self.stop_at or now),
            'opening': opening,
            'cash_payments': cash_payments,
            'reforcos': reforcos,
            'sangrias': sangrias,
            'total_reforco': total_reforco,
            'total_sangria': total_sangria,
            'cash_expected': cash_expected,
            'sangria_fechamento': counted,
            'difference': (counted - cash_expected) if counted is not None else None,
            'methods': methods,
            'total_sales': sum(orders.mapped('amount_total')),
            'orders_count': len(orders),
        }