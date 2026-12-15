# Copyright (C) 2026 - Mauricio Silveira - ATSti Soluções Tecnológicas
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
import csv
import logging
import os

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    CBenef = env["l10n_br_fiscal.icms.cbenef"]
    CST = env["l10n_br_fiscal.cst"]

    csv_path = os.path.join(
        os.path.dirname(__file__),
        "data",
        "l10n_br_fiscal.icms.cbenef.csv",
    )

    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if CBenef.search([("code", "=", row["code"])], limit=1):
                continue

            csts = [
                key[3:]
                for key, value in row.items()
                if key and key.startswith("cst") and value == "SIM"
            ]

            cst_records = CST.search(
                [("code", "in", csts), ("tax_domain", "=", "icms")]
            )

            cbenef = CBenef.create(
                {
                    "code": row["code"],
                    "description": row["descricao"],
                    "icms_cst_ids": [(6, 0, cst_records.ids)],
                }
            )
            _logger.info(
                "Criado cBenef %s com codigo %s e ligado ao(s) CST(s): %s",
                cbenef.description,
                cbenef.code,
                ", ".join(csts),
            )