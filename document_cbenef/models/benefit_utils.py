from odoo import _


def icms_cst_of_line(line):
    """CST do ICMS da linha: o do imposto escolhido ou, sem imposto, o da linha."""
    tax = line.icms_tax_id
    if tax:
        cst = tax.cst_out_id if line.fiscal_operation_type == "out" else tax.cst_in_id
        if cst:
            return cst
    return line.icms_cst_id


def resolve_icms_benefit(benefit, cst):
    """Devolve (benefício, removido) compatível com o CST informado.

    - sem CST, sem benefício ou benefício sem CST na definição: mantém;
    - CST igual: mantém;
    - CST diferente: troca pelo registro irmão (mesmo código e estado);
    - sem irmão: remove (removido=True).
    """
    if not benefit or not cst or not benefit.cst_id or benefit.cst_id == cst:
        return benefit, False
    sibling = benefit.search(
        [
            ("is_benefit", "=", True),
            ("state_from_id", "=", benefit.state_from_id.id),
            ("code", "=", benefit.code),
            ("cst_id", "=", cst.id),
        ],
        limit=1,
    )
    if sibling:
        return sibling, False
    return benefit.browse(), True


def icms_benefit_onchange(line):
    """Ajusta o benefício da linha ao CST atual. Serve para qualquer modelo de
    linha com os campos fiscais (linha fiscal, account.move.line...)."""
    old = line.icms_tax_benefit_id
    if not old:
        return None
    # account.move.line só herda os campos da linha fiscal (_inherits),
    # os métodos ficam na linha fiscal
    fiscal_line = (
        line.fiscal_document_line_id
        if "fiscal_document_line_id" in line._fields
        else line
    )
    if fiscal_line._is_imported():
        return None
    cst = icms_cst_of_line(line)
    new, removed = resolve_icms_benefit(old, cst)
    if new != old:
        line.icms_tax_benefit_id = new
    if removed:
        return {
            "warning": {
                "title": _("Benefício fiscal removido"),
                "message": _(
                    "O benefício %(code)s não se aplica ao CST %(cst)s e foi "
                    "removido da linha."
                )
                % {"code": old.code, "cst": cst.code},
            }
        }
    return None