# models/ir_actions_report.py
import base64

from odoo import models


class IrActionsReport(models.Model):
    _inherit = "ir.actions.report"

    def _render_qweb_pdf(self, report_ref, res_ids=None, data=None):
        res = super()._render_qweb_pdf(report_ref, res_ids=res_ids, data=data)
        report = self._get_report(report_ref)
        if (
            report.report_name == "field_service_custom.report_account_fullist"
            and report.model == "account.move"
            and res_ids
        ):
            self._attach_fullist_to_invoices(res[0], res_ids)
        return res

    def _attach_fullist_to_invoices(self, pdf_content, res_ids):
        if isinstance(res_ids, int):
            res_ids = [res_ids]
        Attachment = self.env["ir.attachment"].sudo()
        datas = base64.b64encode(pdf_content)
        for move in self.env["account.move"].browse(res_ids).exists():
            name = "Relatório - %s.pdf" % (move.name or move.id)
            existing = Attachment.search(
                [
                    ("res_model", "=", "account.move"),
                    ("res_id", "=", move.id),
                    ("name", "=", name),
                ],
                limit=1,
            )
            if existing:
                existing.write({"datas": datas})
            else:
                Attachment.create(
                    {
                        "name": name,
                        "type": "binary",
                        "datas": datas,
                        "res_model": "account.move",
                        "res_id": move.id,
                        "mimetype": "application/pdf",
                    }
                )