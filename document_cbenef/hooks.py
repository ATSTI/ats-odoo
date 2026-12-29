# Copyright (C) 2026 - Mauricio Silveira - ATSti Soluções Tecnológicas
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
import csv
import logging
import os

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

# CST do ICMS -> tipo de benefício (campo benefit_type)
CST_BENEFIT_TYPE = {
    "20": "2",  # redução de base de cálculo
    "30": "1",  # isenta/não tributada com ST
    "40": "1",  # isenção
    "41": "0",  # não incidência
    "50": "4",  # suspensão
    "51": "3",  # diferimento
    "70": "2",  # redução de base de cálculo com ST
}


def post_init_hook(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    CST = env["l10n_br_fiscal.cst"]
    TaxDefinition = env["l10n_br_fiscal.tax.definition"]

    icms_group = env.ref("l10n_br_fiscal.tax_group_icms")
    state_sp = env.ref("base.state_br_sp")

    csv_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "l10n_br_fiscal.icms.cbenef.csv",
    )

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            code = (row["code"] or "").strip().upper()
            description = (row["descricao"] or "").strip()

            # O Odoo exige 8 caracteres começando com a UF. Isso descarta,
            # por exemplo, o SP00SEMCBENEF.
            if len(code) != 8 or not code.startswith(state_sp.code):
                _logger.info("cBenef %s não gera definição de imposto", code)
                continue

            csts = [
                key[3:]
                for key, value in row.items()
                if key
                and key.startswith("cst")
                and (value or "").strip().upper() == "SIM"
            ]
            cst_records = CST.search(
                [("code", "in", csts), ("tax_domain", "=", "icms")]
            )
            if not cst_records:
                _logger.warning("cBenef %s sem CST de ICMS no CSV", code)
                continue

            # uma definição para cada par código + CST
            for cst in cst_records:
                if TaxDefinition.search(
                    [
                        ("is_benefit", "=", True),
                        ("tax_group_id", "=", icms_group.id),
                        ("state_from_id", "=", state_sp.id),
                        ("code", "=", code),
                        ("cst_id", "=", cst.id),
                    ],
                    limit=1,
                ):
                    continue

                TaxDefinition.create(
                    {
                        "tax_group_id": icms_group.id,
                        "custom_tax": True,
                        "is_benefit": True,
                        "code": code,
                        "name": f"{code} - {description}",
                        "description": description,
                        "state_from_id": state_sp.id,
                        "cst_id": cst.id,
                        "benefit_type": CST_BENEFIT_TYPE.get(cst.code, False),
                    }
                )
                _logger.info("Definição %s criada para o CST %s", code, cst.code)