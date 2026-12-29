from odoo import _, api, models

from .benefit_utils import icms_benefit_onchange, resolve_icms_benefit


class DocumentLineMixin(models.AbstractModel):
    _inherit = "l10n_br_fiscal.document.line.mixin"

    # o decorator precisa ser repetido, senão o onchange deixa de disparar
    @api.onchange(
        "icms_base",
        "icms_percent",
        "icms_reduction",
        "icms_value",
        "icms_destination_base",
        "icms_origin_percent",
        "icms_destination_percent",
        "icms_sharing_percent",
        "icms_origin_value",
        "icms_tax_benefit_id",
    )
    def _onchange_icms_fields(self):
        benefit = self.icms_tax_benefit_id
        # benefício sem imposto: mantém o ICMS e o CST que já estão na linha
        if benefit and not benefit.tax_id:
            return
        return super()._onchange_icms_fields()

    def _get_icms_cst_from_tax(self):
        """CST do ICMS mapeado para a linha.

        O icms_cst_id da linha ainda não foi calculado quando o
        _compute_fiscal_tax_ids roda, então o CST vem do imposto mapeado.
        """
        self.ensure_one()
        tax = self.fiscal_tax_ids.filtered(lambda t: t.tax_domain == "icms")[:1]
        if not tax:
            return self.env["l10n_br_fiscal.cst"]
        return tax.cst_out_id if self.fiscal_operation_type == "out" else tax.cst_in_id

    def _compute_fiscal_tax_ids(self):
        # o super() sobrescreve o benefício com o do mapeamento: guarda o atual
        previous = {rec: rec.icms_tax_benefit_id for rec in self}
        res = super()._compute_fiscal_tax_ids()
        for rec in self:
            prev = previous[rec]
            if prev and not prev.icms_regulation_id:
                # escolha manual (sem regulamento) vale mais que o NCM
                benefit = prev
            else:
                # cBenef fixo no NCM tem prioridade sobre o mapeamento
                benefit = rec.ncm_id.icms_tax_benefit_id or rec.icms_tax_benefit_id
            if not benefit:
                continue
            benefit, _removed = resolve_icms_benefit(
                benefit, rec._get_icms_cst_from_tax()
            )
            rec.icms_tax_benefit_id = benefit
        return res

    # ------------------------------------------------------------------
    # Propaga para o NCM o benefício escolhido à mão na linha
    # ------------------------------------------------------------------
    def _propagate_icms_benefit_to_ncm(self):
        if self.env.context.get("skip_ncm_benefit"):
            return
        for line in self:
            benefit = line.icms_tax_benefit_id
            ncm = line.ncm_id
            if not benefit or not ncm or ncm.icms_tax_benefit_id:
                continue
            # Benefício ligado a um regulamento vem do mapeamento automático,
            # não de uma escolha manual: não vira regra do NCM.
            if benefit.icms_regulation_id or line._is_imported():
                continue
            ncm_sudo = ncm.sudo().with_context(skip_ncm_benefit=True)
            ncm_sudo.write({"icms_tax_benefit_id": benefit.id})
            ncm_sudo.message_post(
                body=_(
                    "Benefício fiscal %(benefit)s definido a partir de uma linha "
                    "de documento fiscal por %(user)s."
                )
                % {"benefit": benefit.display_name, "user": self.env.user.name},
                author_id=self.env.user.partner_id.id,
            )

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._propagate_icms_benefit_to_ncm()
        return lines

    def write(self, vals):
        res = super().write(vals)
        # só quando o benefício foi alterado de fato (não ao trocar o NCM)
        if "icms_tax_benefit_id" in vals:
            self._propagate_icms_benefit_to_ncm()
        return res

    @api.onchange("icms_tax_benefit_id")
    def _onchange_icms_tax_benefit_id_set_ncm(self):
        """Grava o benefício no NCM assim que o usuário o escolhe na linha.

        Ao contrário do write, o onchange roda no momento do preenchimento, antes
        de salvar a fatura, para as próximas linhas já puxarem o benefício.
        """
        self._propagate_icms_benefit_to_ncm()

    @api.onchange("icms_tax_id", "icms_cst_id")
    def _onchange_icms_cst_benefit(self):
        return icms_benefit_onchange(self)