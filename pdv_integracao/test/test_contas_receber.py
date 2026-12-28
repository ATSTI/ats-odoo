import json
import sys
from getpass import getpass
import requests


def consultar_faturas_em_aberto(base_url, db, login, password, cod_cliente):
    base_url = base_url.rstrip("/")
    session = requests.Session()

    # 1. Autentica na sessão do Odoo (rota exige auth="user")
    auth_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "db": db,
            "login": login,
            "password": password,
        },
        "id": 1,
    }
    auth_resp = session.post(
        f"{base_url}/web/session/authenticate",
        json=auth_payload,
        timeout=30,
    )
    auth_resp.raise_for_status()
    auth_body = auth_resp.json()
    if "error" in auth_body:
        raise RuntimeError(f"Falha na autenticação: {auth_body['error']}")
    if not auth_body.get("result", {}).get("uid"):
        raise RuntimeError("Login ou senha inválidos.")

    # 2. Consulta somente leitura (valor_pago e juro zerados evitam baixa)
    consulta_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "cod_cliente": int(cod_cliente),
            "caixa": "",
            "aml_id": False,
            "cod_forma": False,
            "valor_pago": "0,00",
            "juro": "0,00",
        },
        "id": 2,
    }
    resp = session.post(
        f"{base_url}/contasconsulta",
        json=consulta_payload,
        timeout=30,
    )
    resp.raise_for_status()
    body = resp.json()
    if "error" in body:
        raise RuntimeError(f"Erro em /contasconsulta: {body['error']}")

    raw_result = body.get("result", "[]")
    faturas = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
    return faturas


if __name__ == "__main__":
    BASE_URL = "https://url_acesso.com.br"
    DB_NAME = "nome_database"
    LOGIN = input("Usuário Odoo: ").strip()
    SENHA = getpass("Senha Odoo: ")
    COD_CLIENTE = input("ID do cliente (cod_cliente): ").strip()

    try:
        faturas = consultar_faturas_em_aberto(
            BASE_URL, DB_NAME, LOGIN, SENHA, COD_CLIENTE
        )
    except Exception as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        sys.exit(1)

    if not faturas:
        print(f"Nenhuma fatura em aberto encontrada para o cliente {COD_CLIENTE}.")
        sys.exit(0)

    print(f"\nFaturas em aberto do cliente {COD_CLIENTE} ({len(faturas)}):")
    for f in faturas:
        print(
            f"- AML {f.get('codigo')} | Fatura: {f.get('fatura')} "
            f"| Valor: R$ {f.get('valor', 0):.2f} "
            f"| Emissão: {f.get('data_fatura')} "
            f"| Vencimento: {f.get('data_vencimento')}"
        )
