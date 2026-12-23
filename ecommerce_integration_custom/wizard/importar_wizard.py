# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import requests
from odoo import _, fields, models
from odoo.exceptions import UserError, ValidationError


class ImportarPedidoOnline(models.TransientModel):
    _name = "importar.pedido.online"
    _description = "Importar Wizard"

    pedido_id = fields.Char(string="Numero Pedido", required=True)
    shopee = fields.Boolean(string="Shopee", default=False)
    meli = fields.Boolean(string="Mercado Livre", default=False)

    def action_importar_pedido(self):
        self.ensure_one()
        pedido_ref = (self.pedido_id or "").strip()

        if not pedido_ref:
            raise ValidationError(_("O campo 'Numero Pedido' é obrigatório."))

        if self.shopee == self.meli:
            raise UserError(_("Selecione exatamente um canal: Shopee ou Mercado Livre."))

        if self.env["sale.order"].search_count([("name", "=", pedido_ref)]):
            raise ValidationError(_("O pedido '%s' já existe no Odoo.") % pedido_ref)

        if self.shopee:
            self._importar_shopee(pedido_ref)
        elif self.meli:
            self._importar_meli(pedido_ref)

        return {"type": "ir.actions.act_window_close"}

    def _importar_shopee(self, pedido_ref):
        shopee_lj = self.env["shopee.config"].search([("name", "ilike", "Felicita")], limit=1)
        if not shopee_lj:
            raise UserError(_("Configuração da Shopee ('Felicita') não encontrada."))

        try:
            shopee_lj.criar_pedido_shopee(pedido_ref)
        except (UserError, ValidationError):
            raise
        except Exception as e:
            raise UserError(_("Erro ao importar pedido da Shopee: %s") % str(e))

    def _importar_meli(self, pedido_ref):
        meli_lj = self.env["meli.config"].search([("name", "ilike", "Felicita")], limit=1)
        if not meli_lj:
            raise UserError(_("Configuração do Mercado Livre ('Felicita') não encontrada."))
        if not meli_lj.access_token:
            raise UserError(_("Token de acesso do Mercado Livre não configurado."))

        headers = {"Authorization": f"Bearer {meli_lj.access_token}"}
        order_ids = self._buscar_ids_pedidos_meli(pedido_ref, headers)

        for order_id in order_ids:
            try:
                meli_lj.cria_pedido_meli(order_id, headers)
            except (UserError, ValidationError):
                raise
            except Exception as e:
                raise UserError(_("Erro ao criar pedido %s do Mercado Livre: %s") % (order_id, str(e)))

    def _buscar_ids_pedidos_meli(self, pedido_ref, headers):
        data = self._meli_get(f"https://api.mercadolibre.com/orders/{pedido_ref}", headers, allow_not_found=True)

        if data is not None:
            order_id = data.get("id")
            if not order_id:
                raise UserError(_("Resposta inválida da API de pedidos do Mercado Livre."))
            return [order_id]

        pack_data = self._meli_get(f"https://api.mercadolibre.com/packs/{pedido_ref}", headers, allow_not_found=False)
        orders = pack_data.get("orders") or []
        if not orders:
            raise UserError(_("Nenhum pedido encontrado no pack '%s' do Mercado Livre.") % pedido_ref)

        return [od["id"] for od in orders if od.get("id")]

    def _meli_get(self, url, headers, allow_not_found=False):
        try:
            response = requests.get(url, headers=headers, timeout=15)
        except requests.Timeout:
            raise UserError(_("Tempo limite excedido ao conectar com a API do Mercado Livre."))
        except requests.RequestException as e:
            raise UserError(_("Falha de conexão com o Mercado Livre: %s") % str(e))

        try:
            payload = response.json()
        except ValueError:
            payload = {}

        if response.status_code == 200:
            return payload

        if allow_not_found and response.status_code == 404:
            return None

        if response.status_code == 401:
            raise UserError(_("Token do Mercado Livre expirado ou inválido (401). Renove a autenticação."))

        erro_msg = payload.get("message") or payload.get("error") or response.text or _("Erro desconhecido")
        raise UserError(_("Erro na API do Mercado Livre (HTTP %s): %s") % (response.status_code, erro_msg))