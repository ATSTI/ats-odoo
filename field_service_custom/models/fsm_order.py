# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)

DEFAULT_TIMESHEET_PRODUCT_ID = 39


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    loc_location = fields.Char(
        related="location_id.partner_id.contact_address",
        string="Endereço do Local",
    )
    customer_address = fields.Char(
        string="Endereço",
        related="customer_id.contact_address",
        store=False,
    )

    @api.onchange("person_id")
    def _onchange_person_id(self):
        if not self.person_id:
            return

        person = self.person_id
        self.person_ids = [(6, 0, [person.id])]

        Employee = self.env["hr.employee"]
        employee = Employee.search([("name", "=", person.name)])
        if len(employee) > 1:
            raise UserError(
                _(
                    "Muitos funcionarios encontrados para o mesmo Usuario; "
                    "Definições > Usuarios > Usuario escolhido > Funcionarios."
                )
            )
        if not employee:
            employee = Employee.create(
                {
                    "name": person.name,
                    "work_email": person.email,
                    "resource_calendar_id": person.calendar_id.id,
                    "work_phone": person.phone,
                }
            )

        already_has_line = self.employee_timesheet_ids.filtered(
            lambda l: l.employee_id == employee
        )
        if not already_has_line:
            product = self.env["product.product"].browse(DEFAULT_TIMESHEET_PRODUCT_ID)
            self.employee_timesheet_ids = [
                (
                    0,
                    0,
                    {
                        "employee_id": employee.id,
                        "product_id": product.id,
                        "name": product.name,
                        "unit_amount": 1,
                    },
                )
            ]

    def _get_names_with_people(self, record):
        parts = (record.name or "").split(" - ")
        old_name = parts[-1].strip() if parts else record.name
        names = " - ".join(person.name for person in record.person_ids)
        return f"{names} - {old_name}"

    def write(self, vals):
        res = super().write(vals)
        if "person_ids" in vals or "person_id" in vals:
            for record in self:
                if record.person_ids:
                    record.update({"name": self._get_names_with_people(record)})
        return res

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for record in records:
            if record.person_ids:
                record.update({"name": self._get_names_with_people(record)})
            record._create_calendar_event()
        return records

    def name_get(self):
        result = []
        for order in self:
            partner = order.location_id.partner_id
            display_name = partner.name if partner and partner.name else "Sem nome definido"
            result.append((order.id, display_name))
        return result

    @api.constrains("person_ids", "scheduled_date_start", "scheduled_date_end")
    def _check_person_schedule_overlap(self):
        for record in self:
            if not record.person_ids:
                continue
            if not record.scheduled_date_start or not record.scheduled_date_end:
                continue

            overlapping = self.env["fsm.order"].search(
                [
                    ("id", "!=", record.id),
                    ("person_ids", "in", record.person_ids.ids),
                    ("scheduled_date_start", "<=", record.scheduled_date_end),
                    ("scheduled_date_end", ">=", record.scheduled_date_start),
                ],
                limit=1,
            )
            if overlapping:
                raise UserError(
                    _(
                        "Horário indisponível! Já existe um agendamento "
                        "para esta funcionária nesse período."
                    )
                )

    def action_complete(self):
        res = super().action_complete()
        self._check_person_schedule_overlap()
        return res

    # def _get_purchase_fiscal_operation(self, company):
    #     """Operação fiscal de compra para as faturas de fornecedor.

    #     Ordem: campo na empresa (l10n_br_purchase) ->
    #     parâmetro de sistema 'fsm_custom.purchase_fiscal_operation_id'.
    #     Se nenhum existir, retorna vazio (fatura sem operação fiscal).
    #     """
    #     Operation = self.env["l10n_br_fiscal.operation"]
    #     if "purchase_fiscal_operation_id" in company._fields:
    #         operation = company.purchase_fiscal_operation_id
    #         if operation:
    #             return operation
    #     param = (
    #         self.env["ir.config_parameter"]
    #         .sudo()
    #         .get_param("fsm_custom.purchase_fiscal_operation_id")
    #     )
    #     if param and param.isdigit():
    #         return Operation.browse(int(param)).exists()
    #     return Operation

    def prepare_bills(self):
        self.ensure_one()
        company = self.company_id or self.env.company
        partner = self.person_id.partner_id

        journal = self.env["account.journal"].search(
            [
                ("company_id", "=", company.id),
                ("type", "=", "purchase"),
                ("active", "=", True),
            ],
            limit=1,
        )
        fpos = partner.property_account_position_id

        Move = self.env["account.move"]
        MoveLine = self.env["account.move.line"]

        analytic_distribution = (
            {str(self.location_id.analytic_account_id.id): 100.0}
            if self.location_id.analytic_account_id
            else {}
        )

        invoice_line_vals = []
        for cost in self.contractor_cost_ids:
            product = cost.product_id
            template = product.product_tmpl_id
            account = template.get_product_accounts()["expense"]
            taxes = fpos.map_tax(template.supplier_taxes_id)

            line_vals = {
                "date_line": self.scheduled_date_start,
                "analytic_distribution": analytic_distribution,
                "product_id": product.id,
                "product_uom_id": product.uom_id.id,
                "quantity": cost.quantity,
                "name": product.display_name,
                "price_unit": cost.price_unit,
                "account_id": account.id,
                "fsm_order_ids": [(4, self.id)],
                "tax_ids": [(6, 0, taxes.ids)],
            }

            if "fiscal_operation_id" in MoveLine._fields:
                line_vals["fiscal_operation_id"] = False
            if "fiscal_operation_line_id" in MoveLine._fields:
                line_vals["fiscal_operation_line_id"] = False
            if "fiscal_quantity" in MoveLine._fields:
                line_vals["fiscal_quantity"] = cost.quantity
            if "fiscal_price" in MoveLine._fields:
                line_vals["fiscal_price"] = cost.price_unit

            invoice_line_vals.append((0, 0, line_vals))

        vals = {
            "partner_id": partner.id,
            "move_type": "in_invoice",
            "invoice_date": fields.Date.context_today(self),
            "journal_id": journal.id or False,
            "fiscal_position_id": fpos.id or False,
            "fsm_order_ids": [(4, self.id)],
            "company_id": company.id,
            "invoice_line_ids": invoice_line_vals,
            "team_id": False,
        }
        if "fiscal_operation_id" in Move._fields:
            vals["fiscal_operation_id"] = False
        if "document_type_id" in Move._fields:
            vals["document_type_id"] = False
        if self.operating_unit_id:
            vals["operating_unit_id"] = self.operating_unit_id.id
        return vals

    def create_bills(self):
        self.ensure_one()
        vals = self.prepare_bills()
        bill = self.env["account.move"].sudo().create(vals)

        if "fiscal_operation_id" in bill._fields and (
            bill.fiscal_operation_id or bill.document_type_id
        ):
            _logger.warning(
                "[FSM BILL] fatura %s voltou com vínculo fiscal (op=%s doc=%s)",
                bill.id,
                bill.fiscal_operation_id.display_name,
                bill.document_type_id.display_name,
            )

        # bill.action_post()
        return bill
    
    def account_prepare_invoice(self):
        self.ensure_one()
        if not self.customer_id:
            raise ValidationError(_("Customer empty"))

        company = self.company_id or self.env.company
        customer = self.customer_id
        location_customer = self.location_id.customer_id

        if self.bill_to == "contact":
            billed_partner = customer
        else:
            billed_partner = location_customer or customer

        price_list = billed_partner.property_product_pricelist
        fpos = billed_partner.property_account_position_id

        invoice_exists = self.env["account.move"].search(
            [
                ("partner_id", "=", billed_partner.id),
                ("move_type", "=", "out_invoice"),
                ("state", "=", "draft"),
                ("company_id", "=", company.id),
            ]
        )
        if len(invoice_exists) > 1:
            raise UserError(
                _("Mais de uma Fatura Aberta Foi Encontrada para este Parceiro")
            )

        fiscal_operation = company.sale_fiscal_operation_id

        if not invoice_exists:
            journal = self.env["account.journal"].search(
                [
                    ("company_id", "=", company.id),
                    ("type", "=", "sale"),
                    ("active", "=", True),
                ],
                limit=1,
            )
            invoice_vals = {
                "partner_id": billed_partner.id,
                "journal_id": journal.id or False,
                "fiscal_position_id": fpos.id or False,
                "move_type": "out_invoice",
                "fsm_order_ids": [(4, self.id)],
                "company_id": company.id,
                "team_id": False,
                "fiscal_operation_id": fiscal_operation.id if fiscal_operation else False,
                "document_type_id": company.document_type_id.id
                if company.document_type_id
                else False,
            }
            if self.operating_unit_id:
                invoice_vals["operating_unit_id"] = self.operating_unit_id.id
        else:
            invoice_vals = {
                "partner_id": billed_partner.id,
                "move_type": "out_invoice",
                "fsm_order_ids": [(4, self.id)],
                "existing_invoice": invoice_exists.id,
            }

        invoice_line_vals = []
        for line in self.employee_timesheet_ids:
            product = line.product_id
            price = price_list._get_product_price(
                product=product,
                quantity=line.unit_amount,
                uom=product.uom_id,
                date=fields.Date.today(),
            )
            account = product.product_tmpl_id.get_product_accounts()["income"]

            fiscal_operation_line = False
            if fiscal_operation:
                fiscal_operation_line = fiscal_operation.line_definition(
                    company=company,
                    partner=billed_partner,
                    product=product,
                    ind_final=None,
                )

            invoice_line_vals.append(
                (
                    0,
                    0,
                    {
                        "date_line": self.scheduled_date_start,
                        "product_id": product.id,
                        "product_uom_id": product.uom_id.id,
                        "analytic_distribution": {str(line.account_id.id): 100.0}
                        if line.account_id
                        else {},
                        "quantity": line.unit_amount,
                        "fiscal_quantity": line.unit_amount,
                        "fiscal_price": price,
                        "name": line.name,
                        "price_unit": price,
                        "account_id": account.id,
                        "fsm_order_ids": [(4, self.id)],
                        "fiscal_operation_id": fiscal_operation.id if fiscal_operation else False,
                        "fiscal_operation_line_id": fiscal_operation_line.id
                        if fiscal_operation_line
                        else False,
                        "ncm_id": product.ncm_id.id if product.ncm_id else False,
                        "nbs_id": product.nbs_id.id if product.nbs_id else False,
                        "service_type_id": product.service_type_id.id
                        if product.service_type_id
                        else False,
                        "tax_icms_or_issqn": "issqn" if product.service_type_id else "icms",
                    },
                )
            )

        invoice_vals["invoice_line_ids"] = invoice_line_vals
        return invoice_vals

    def account_create_invoice(self):
        self.ensure_one()
        invoice_vals = self.account_prepare_invoice()

        if invoice_vals.get("existing_invoice"):
            invoice = self.env["account.move"].browse(invoice_vals["existing_invoice"])
            invoice.write(
                {
                    "fsm_order_ids": [(4, self.id)],
                    "invoice_line_ids": invoice_vals.get("invoice_line_ids", []),
                }
            )
        else:
            invoice = self.env["account.move"].sudo().create(invoice_vals)

        for line in invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        ):
            line._onchange_fiscal_taxes()

        self.account_stage = "invoiced"
        return invoice


class FSMOrderCost(models.Model):
    _inherit = "fsm.order.cost"

    @api.onchange("product_id")
    def onchange_product_id(self):
        for cost in self:
            cost.price_unit = cost.product_id.lst_price