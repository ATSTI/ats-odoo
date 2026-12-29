
from odoo import models, _, api, fields
from odoo.exceptions import UserError
from odoo.addons.l10n_br_nfe_spec.models.v4_0.tipos_basico_v4_00 import (
    TUFEMI,
)

GUIATRANSITO_TPGUIA = [
    ("1", "GTA"),
    ("2", "TTA"),
    ("3", "DTA"),
    ("4", "ATV"),
    ("5", "PTV"),
    ("6", "GTV"),
    ("7", "Guia Florestal (DOF, SisFlora - PA e MT, SIAM - MG)"),
] 

class AccountMove(models.Model):
    _inherit = "account.move"
    _inherits = {"l10n_br_fiscal.document": "fiscal_document_id"}

    nfe40_guiaTransito = fields.Many2one(
        comodel_name="nfe.40.guiatransito",
        string='Agropecuária',
        copy=False,
    )

    nfe40_tpGuia = fields.Selection(
        GUIATRANSITO_TPGUIA,
        string="Tipo da Guia: 1 - GTA; 2 - TTA; 3",
        xsd_required=True,
        help=(
            "Tipo da Guia: 1 - GTA; 2 - TTA; 3 - DTA; 4 - ATV; 5 - PTV; 6 - "
            "GTV; 7 - Guia Florestal (DOF, SisFlora - PA e MT, SIAM - MG)"
        ),
    )

    nfe40_UFGuia = fields.Selection(
        TUFEMI, string="UFGuia", xsd_required=True, xsd_type="TUfEmi"
    )

    nfe40_serieGuia = fields.Char(string="Série da Guia")

    nfe40_nGuia = fields.Char(string="Número da Guia", xsd_required=True)

    nfe40_defensivo = fields.One2many(
        "res.defensivo",
        "nfe_defensivo_agropecuario_id",
        string='Defensivo Agrícola',
        copy=False,
    )


class ResDefensivo(models.Model):
    _name = "res.defensivo"
    _description = "Documento Fiscal Agronômico - Defensivo Agrícola"

    nfe_defensivo_agropecuario_id = fields.Many2one(
        comodel_name="account.move", string="Documento Fiscal Agronômico",
    )
    nfe40_nReceituario = fields.Char(
        string="Número do Receituário ou Receita",
        help="Número do Receituário ou Receita do Defensivo / Agrotóxico",
    )

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Responsável Técnico",
    )

    nfe40_CPFRespTec = fields.Char(
        related="partner_id.cnpj_cpf",
        string="CPF",
        help="CPF do Responsável Técnico pelo receituário",
        store=True
    )

class GuiaTransito(models.Model):    
    _name = "nfe.40.guiatransito"

    nfe40_tpGuia = fields.Selection(
        GUIATRANSITO_TPGUIA,
        string="Tipo da Guia: 1 - GTA; 2 - TTA; 3",
        help=(
            "Tipo da Guia: 1 - GTA; 2 - TTA; 3 - DTA; 4 - ATV; 5 - PTV; 6 - "
            "GTV; 7 - Guia Florestal (DOF, SisFlora - PA e MT, SIAM - MG)"
        ),
    )

    nfe40_UFGuia = fields.Selection(
        TUFEMI, string="UFGuia", 
    )

    nfe40_serieGuia = fields.Char(string="Série da Guia")

    nfe40_nGuia = fields.Char(string="Número da Guia")