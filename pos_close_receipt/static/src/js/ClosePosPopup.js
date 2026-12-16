/** @odoo-module **/

import ClosePosPopup from 'point_of_sale.ClosePosPopup';
import Registries from 'point_of_sale.Registries';
import { parse } from 'web.field_utils';

const REPORT_NAME = 'pos_close_receipt.report_pos_session_close';

const ClosePosPopupReceipt = (ClosePosPopup) =>
    class extends ClosePosPopup {
        /**
         * Valor contado em dinheiro digitado no popup (ou null se não houver).
         */
        _getCountedCash() {
            const cash = this.defaultCashDetails;
            if (!cash || !this.state.payments || !this.state.payments[cash.id]) {
                return null;
            }
            const raw = this.state.payments[cash.id].counted;
            if (typeof raw === 'number') {
                return raw;
            }
            try {
                return parse.float(String(raw));
            } catch (e) {
                const n = parseFloat(String(raw).replace(/\./g, '').replace(',', '.'));
                return isNaN(n) ? null : n;
            }
        }

        /**
         * Abre o PDF do recibo em nova aba. Sem await antes do window.open,
         * para o navegador não bloquear como popup.
         */
        printCloseReceipt() {
            const sessionId = this.env.pos.pos_session.id;
            const counted = this._getCountedCash();
            let url = `/report/pdf/${REPORT_NAME}/${sessionId}`;
            if (counted !== null && counted !== undefined) {
                const options = encodeURIComponent(JSON.stringify({ counted_cash: counted }));
                url += `?options=${options}`;
            }
            window.open(url, '_blank');
        }
    };

Registries.Component.extend(ClosePosPopup, ClosePosPopupReceipt);

export default ClosePosPopupReceipt;