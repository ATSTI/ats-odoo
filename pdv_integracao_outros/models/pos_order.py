# -*- coding:utf-8 -*-

from odoo import models
from datetime import datetime
import time
import logging
import os
import fnmatch
import json


_logger = logging.getLogger(__name__)

class PosSession(models.Model):
    _inherit = 'pos.session'

    def _path_file(self):
        path_file = '/opt/odoo16/arquivos' + '_' + self._cr.dbname
        return path_file

    def _path_file_return(self):
        path_file_return = '/opt/odoo16/retornos/retorno_%s.json' %(self._cr.dbname)
        return path_file_return

    def excluir_pedido_pos(self, pos_id, pos_cx):
        pos = self.env['pos.order'].browse([pos_id])
        if pos.session_id.id == pos_cx:
            for pay in pos.payment_ids:
                pay.unlink()
            # for pick in pos.picking_ids:    
                # wiz = self.env['stock.return.picking']
                # pick_new = wiz._create_returns(pick)
                # pk = self.env['stock.picking'].browse([pick_new])
                #back = pick._create_backorder()
                #pick.button_validate()
            pos.write({'state': 'cancel'})

    # def produto_corrige_ncm(self):
    #     origem = odoorpc.ODOO('url', port=8069)
    #     origem.login('url', 'user', 'password')
    #     a_prod = origem.env['product.product']
    #     b_prod = self.env['product.product']
    #     arq = open('/var/www/webroot/ncm_nao_encontrado.txt', '+r')
    #     itens = []
    #     for item in arq.readlines():
    #         itens.append(int(item.strip()))
    #     prod_b = b_prod.search([('ncm_id', '=', False), ('type', '=', 'product'), ('id', 'not in', itens)], order="id", limit=100)
    #     prod_a = a_prod.browse(prod_b._ids)
    #     arqx = open('/var/www/webroot/ncm_nao_encontrado.txt', '+a')
    #     for prd in prod_a:
    #         prod = b_prod.search([('default_code', '=', prd.default_code)])
    #         if prod:
    #             ncm = prd.product_tmpl_id.fiscal_classification_id.code
    #             if not ncm:
    #                 continue
    #             pr_ncm = self.env['l10n_br_fiscal.ncm'].search([('code', '=', ncm)])
    #             if not pr_ncm:
    #                 pr_ncm = self.env['l10n_br_fiscal.ncm'].search([('code', 'ilike', ncm[:7])], limit=1)
    #             if pr_ncm:
    #                 #_logger.info(f"ITEM : {prod.default_code}")
    #                 vp = {}
    #                 fiscal_genre_id = self.env["l10n_br_fiscal.product.genre"].search([("code", "=", ncm[0:2])])
    #                 vp['ncm_id'] = pr_ncm[0]
    #                 if fiscal_genre_id:
    #                     vp['fiscal_genre_id'] = fiscal_genre_id[0]
    #                 if not prod.fiscal_type:
    #                     vp['fiscal_type'] = '00'
    #                 if not prod.icms_origin:
    #                     vp['icms_origin'] = '0'
    #                 if len(vp):
    #                     prod.write(vp)
    #             else:
    #                 _logger.info(f"NCM nao encontrado : {ncm}, produto {prd.default_code}")
    #                 if prod.id not in itens:
    #                     arqx.write(str(prod.id) + '\n')
    #                 continue
    #     arq.close()
    #     arqx.close()
    
    def baixa_pagamentos(self, move_line_id, journal_id, caixa, valor, cod_forma, juros):
        if journal_id and journal_id.type in ('cash','bank'):
            invoices = move_line_id
            # amount = self._compute_payment_amount(invoices=invoices) if self.multi else self.amount
            if move_line_id.amount_residual > valor or ((move_line_id.amount_residual - valor) > 0.01):
                baixar_tudo = 'open'
            else:
                baixar_tudo = 'reconcile'
            bank_account = invoices.partner_bank_id or invoices.partner_bank_account_id
            # pmt_communication = self._prepare_communication(invoices)

            payment_type = 'inbound'# if move_line_id.debit else 'outbound'
            payment_methods = \
                payment_type == 'inbound' and \
                journal_id.inbound_payment_method_ids or \
                journal_id.outbound_payment_method_ids
            payment_method_id = payment_methods and payment_methods[0] or False
            vals = {
                'journal_id': journal_id.id,
                'payment_method_id': payment_method_id.id,
                'payment_date': datetime.now(),
                'communication': invoices.name,
                'invoice_ids': [(6, 0, invoices.ids)],
                'payment_type': payment_type,
                'amount': valor,
                'currency_id': journal_id.company_id.currency_id.id,
                'partner_id': move_line_id.partner_id.id,
                'partner_type': 'customer',
                'partner_bank_account_id': bank_account.id,
                'multi': False,
                'payment_difference_handling': baixar_tudo,
                'writeoff_label': 'importados'
            }
            Payment = self.env['account.payment']
            pay = Payment.create(vals)
            pay.post()

    def _limpar_arquivo(self, caminho_arquivo):
        # 2 dias em segundos
        LIMITE = 2 * 24 * 60 * 60
        agora = time.time()

        if os.path.exists(caminho_arquivo):
            idade = agora - os.path.getmtime(caminho_arquivo)
            if idade > LIMITE:
                os.remove(caminho_arquivo)
   
    def get_pos_config(self, user):
        ses_conf = self.env['pos.config']
        ses_config_ids = ses_conf.search([])
        for cn in ses_config_ids:
            for employee in cn.employee_ids:
                if employee.user_id.id == user:
                    return cn
        return False

    def insere_caixa_integracao(self):
        # lê arquivos na pasta
        path_file = self._path_file()
        path_file_return = self._path_file_return()
        arquivos = sorted(fnmatch.filter(os.listdir(path_file), "cai_*.json"))
        # para cada arquivo na pasta
        num_arq = 1
        user_adic = []
        ses = self.env['pos.session']

        for i in arquivos:
            with open(os.path.join(path_file, i), mode="r") as f:
                arq = json.load(f)

            ses_config = self.get_pos_config(arq['user_id'])
            if not ses_config:
                # nao encontrou um pos_config para este usuario
                continue

            num_arq += 1

            # buscar pedido ja existe
            caixa = "-%s" % (arq['caixa'])
            session = ses.search(
                [('config_id', '=', ses_config.id), ('name', '=like', '%' + caixa)],
                order='id desc', limit=3,
            )
            state = arq["state"]

            if session:
                sesd = []
                for px in session:
                    try:
                        if state != "closed":
                            # nada a fechar; apenas reporta a sessão encontrada
                            pass
                        elif px.state == "opened":
                            # 1) muda para closing_control
                            px.action_pos_session_closing_control()
                            # 2) se ficou em closing_control, informa o "contado"
                            #    como o saldo teórico (diferença = 0) e valida
                            if px.state == "closing_control":
                                if px.cash_journal_id:
                                    px.post_closing_cash_details(px.cash_register_balance_end)
                                result = px.action_pos_session_validate()
                                if isinstance(result, dict) and result.get('res_model') == 'pos.close.session.wizard':
                                    wizard = self.env['pos.close.session.wizard'].browse(result['res_id'])
                                    wizard.action_force_close_session()
                        elif px.state == "closing_control":
                            # já estava em fechamento: só informa o contado e valida
                            if px.cash_journal_id:
                                px.post_closing_cash_details(px.cash_register_balance_end)
                            result = px.action_pos_session_validate()
                            if isinstance(result, dict) and result.get('res_model') == 'pos.close.session.wizard':
                                wizard = self.env['pos.close.session.wizard'].browse(result['res_id'])
                                wizard.action_force_close_session()
                        else:
                            # estado inesperado (ex: já 'closed'): só reporta
                            pass

                        # reporta a sessão processada (independente do estado final)
                        px_ids = {
                            'tipo': 'sessao',
                            'user_id': px.user_id.id,
                            'name': px.name,
                            'caixa': px.name[px.name.find('-') + 1:],
                        }
                        sesd.append(px_ids)

                    except Exception as e:
                        _logger.error("Falha ao fechar sessão %s: %s", px.name, e)
                        # segue para a próxima sessão; não aborta o loop

                with open(path_file_return, 'a+') as tfile:
                    for items in list(sesd):
                        tfile.write('%s,' % items)

                self._limpar_arquivo(os.path.join(path_file, i))
                continue

            # ---- criação de sessão nova (fluxo original) ----
            vals = {}
            vals["start_at"] = arq["start_at"]
            usuario = self.env['res.users'].browse(arq["user_id"])
            vals["user_id"] = usuario.id

            if usuario.id in user_adic:
                continue
            user_adic.append(usuario.id)

            session_open = ses.search([('user_id', '=', usuario.id), ('state', '=', 'opened')])
            if session_open:
                continue

            ses_id = []
            vals['config_id'] = ses_config.id
            ses_id = ses.create(vals)

            if ses_id:
                caixa = f"{ses_id.name}{caixa}"
                ses_id.write({"name": caixa})
                ses_id.set_cashbox_pos(0.0, '')

            sesd = []
            for px in ses_id:
                px_ids = {
                    'tipo': 'sessao',
                    'user_id': px.user_id.id,
                    'name': px.name,
                    'caixa': px.name[px.name.find('-') + 1:],
                }
                sesd.append(px_ids)

            with open(path_file_return, 'a+') as tfile:
                for items in list(sesd):
                    tfile.write('%s,' % items)

    def _recalcula_totais(self, ped_id):
        """Replica _onchange_amount_all para uso server-side."""
        PosOrder = self.env['pos.order']
        currency = ped_id.pricelist_id.currency_id
        ped_id.amount_paid = sum(p.amount for p in ped_id.payment_ids)
        ped_id.amount_return = sum(
            p.amount < 0 and p.amount or 0 for p in ped_id.payment_ids)
        ped_id.amount_tax = currency.round(
            sum(PosOrder._amount_line_tax(line, ped_id.fiscal_position_id)
                for line in ped_id.lines))
        amount_untaxed = currency.round(
            sum(line.price_subtotal for line in ped_id.lines))
        ped_id.amount_total = ped_id.amount_tax + amount_untaxed

    def insere_pedido_integracao(self):
        """Le arquivos json de pedidos e cria os pos.order.
        O desconto vem do script externo JA em percentual (0-100) e com
        a ultima linha fechando o total — o Odoo NAO deve recalcular."""
        path_file = self._path_file()
        path_file_return = self._path_file_return()
        arquivos = sorted(fnmatch.filter(os.listdir(path_file), "ped_*.json"))
        num_arq = 1
        ses = 0

        for i in arquivos:
            nome_arq = i[:i.index('.')][4:]
            if num_arq == 50:
                continue
            num_arq += 1

            with open(path_file + '/' + i, encoding='utf-8') as f:
                ped = json.load(f)

            user = ped['user_id']
            ses_config = self.get_pos_config(user)
            if not ses_config:
                continue

            user_id = self.env['res.users'].search([('id', '=', user)])

            pos = self.env['pos.order']
            pedido = pos.search([
                ('name', '=', nome_arq),
                ('session_id.config_id', '=', ses_config.id),
            ])
            if not pedido:
                pedido = pos.search([
                    ('pos_reference', '=', nome_arq),
                    ('session_id.config_id', '=', ses_config.id),
                ])
            if pedido:
                ses = pedido.session_id
                os.remove(path_file + '/' + i)
                continue

            session = self.env['pos.session']
            prt_obj = self.env['res.partner']
            prod_obj = self.env['product.product']
            session_name = f"-{str(ped['pos_session_id'])}"
            ses = session.search([
                ('name', '=like', '%' + session_name),
                ('config_id', '=', ses_config.id),
            ])
            if not ses:
                continue

            _logger.info(f"Inserido PEDIDO : {nome_arq}")

            # -------- cliente --------
            cli_n = ped['nomecliente']
            if cli_n == 'Cliente do Sistema':
                cli_n = 'Consumidor'
            prt = prt_obj.search([('name', '=', cli_n)], limit=1)
            if not prt:
                prt = prt_obj.search([('name', 'ilike', cli_n)], limit=1)
            if not prt:
                prt = prt_obj.search([('id', '=', ped['partner_id'])])
            if not prt:
                continue

            # -------- header do pedido (SEM amount_*) --------
            vals = {
                'name': ped['name'],
                'session_id': ses.id,
                'date_order': ped['date_order'][:19],
                'partner_id': prt.id,
                'pos_reference': ped['pos_reference'],
                'company_id': ses.company_id.id,
                'pricelist_id': 1,
                # NOT NULL sem compute imediato no create: precisam ir com valor.
                # O _compute_amount_all sobrescreve quando as lines forem criadas.
                'amount_tax': 0.0,
                'amount_total': 0.0,
                'amount_paid': 0.0,
                'amount_return': 0.0,                
            }
            if user_id:
                vals['user_id'] = user_id.id
            else:
                vals['note'] = f"USER: {ped['user_id']}"
                vals['user_id'] = ses.user_id.id

            ped_id = pos.create(vals)

            # -------- linhas --------
            # O script externo ja manda 'discount' em percentual e com a
            # ultima linha fechando a conta. NAO recalcular.
            list_adi = []
            troca_total = 0.0
            for line_ids in ped['lines']:
                line = line_ids[2]
                codpro = line['product_id']

                if isinstance(codpro, int):
                    prd = prod_obj.sudo().search([('id', '=', codpro)], limit=1)
                else:
                    prd = prod_obj.sudo().search([('default_code', '=', codpro)], limit=1)
                if prd and (
                       (prd.default_code != line.get('codpro') and
                       (prd.name != line.get('name')))
                    ):
                    prd = prod_obj.sudo().search(
                        [('default_code', '=', line['codpro'])], limit=1)

                descricao = line['name']
                is_troca = 'troca' in descricao.lower() or 'devolucao' in descricao.lower()

                if not prd and is_troca:
                    prd = prod_obj.search([('default_code', '=', 'troca')], limit=1)
                if not prd:
                    prd = prod_obj.sudo().search(
                        [('name', 'ilike', line['name'])], limit=1)
                    if len(str(line['product_id'])) < 10 and not prd:
                        prd = prod_obj.search([('id', '=', line['product_id'])], limit=1)
                    if not prd:
                        prd = prod_obj.search([('default_code', '=', '321')], limit=1)
                        descricao = f"{descricao} - PRODUTO NAO LOCALIZADO"

                # Garante que preço unitário e quantidade tenham os sinais corretos
                qty = float(line.get('qty') or 0.0)
                price_unit = float(line.get('price_unit') or 0.0)

                if is_troca:
                    # Padrão Odoo POS: preço positivo e quantidade negativa
                    price_unit = abs(price_unit)
                    qty = -abs(qty)
                    troca_total += price_unit * qty  # Já vai somar negativo

                # percentual EXATO vindo do script externo (0-100)
                perc = float(line.get('discount') or 0.0)
                if perc < 0:
                    perc = 0.0
                elif perc > 100:
                    perc = 100.0

                # Calcular primeiro o preço unitário com desconto
                price = price_unit * (1 - (perc or 0.0) / 100.0)
                subtotal = price * qty

                vals_item = {
                    'name': descricao,
                    'product_id': prd.id,
                    'full_product_name': line['name'],
                    'qty': qty,
                    'price_unit': price_unit,
                    'discount': perc,
                    'price_subtotal': subtotal,
                    'price_subtotal_incl': subtotal,
                }

                list_adi.append(vals_item)

            # --- NOVO BLOCO: Ajusta centavos na linha de troca antes de gravar ---
            total_itens = round(sum(item['price_subtotal_incl'] for item in list_adi), 2)
            total_pags = round(sum(
                pag_ids[2]['amount'] for pag_ids in ped['statement_ids']
                if pag_ids[2]['journal'] not in ('R-', 'S-', 'U-')
            ), 2)
            diff_troca = round(total_itens - total_pags, 2)

            # Se sobrou diferença pequena (ex: 0.01 ou -0.01) e existe linha de troca, absorve nela
            if 0 < abs(diff_troca) <= 0.05:
                for item in reversed(list_adi):
                    if item['qty'] < 0:  # É a linha de troca
                        novo_sub = round(item['price_subtotal_incl'] - diff_troca, 2)
                        item['price_subtotal'] = novo_sub
                        item['price_subtotal_incl'] = novo_sub
                        item['price_unit'] = abs(novo_sub / item['qty'])
                        break

            # Agora grava as linhas já fechadas no pedido
            for vals_item in list_adi:
                ped_id.write({'lines': [(0, 0, vals_item)]})

            # -------- pagamentos --------
            metodo_pag = ''
            falha_pag = True
            for pag_ids in ped['statement_ids']:
                pag = pag_ids[2]
                if pag['journal'] in ('R-', 'S-', 'U-'):
                    continue
                jrn = self.env['account.journal'].search([
                    ('name', 'like', pag['journal']),
                    ('company_id', '=', ses.company_id.id),
                ])
                if not jrn:
                    ses.message_post(body=_(
                        "ERRO DIARIO NAO ENCONTRADO: %s - %s"
                    ) % (ped['name'], pag['journal']))
                    falha_pag = False
                    continue
                metodo_pag = self.env['pos.payment.method'].search([
                    ('name', 'ilike', jrn.name[:2]),
                    ('company_id', '=', ses.company_id.id),
                ])
                vals_pag = {
                    'name': pag['name'],
                    'amount': pag['amount'],
                    'payment_method_id': metodo_pag.id,
                    'payment_date': pag['date'][:10],
                    'session_id': ses.id,
                }
                ped_id.write({'payment_ids': [(0, 0, vals_pag)]})

            # recalcula totais server-side (Odoo 16 nao tem compute em amount_*)
            self._recalcula_totais(ped_id)

            # ---- AJUSTE: total do pedido = valor pago ----
            # O script externo fecha o total pago; o Odoo recalcula pelas linhas
            # e pode dar diferenca (desconto de forma de pagamento, arredondamento).
            # Absorvemos a diferenca como desconto na ultima linha para que
            # amount_total == amount_paid e action_pos_order_paid() funcione.
            total_linhas = round(ped_id.amount_total, 2)
            total_pago = round(sum(p.amount for p in ped_id.payment_ids), 2)
            diff = round(total_linhas - total_pago, 2)

            if abs(diff) >= 0.01 and ped_id.lines:
                ultima = ped_id.lines[-1]
                base = ultima.price_unit * ultima.qty
                if base > 0:
                    novo_desc = ultima.discount + (diff / base * 100.0)
                    novo_desc = max(0.0, min(100.0, novo_desc))
                    ultima.write({'discount': novo_desc})
                else:
                    pag = ped_id.payment_ids[:1]
                    if pag:
                        pag.write({'amount': round(pag.amount - diff, 2)})

                self._recalcula_totais(ped_id)

                _logger.info(
                    "AJUSTE TOTAL pedido %s: total_linhas=%s pago=%s diff=%s "
                    "-> total=%s pago=%s",
                    ped_id.name, total_linhas, total_pago, diff,
                    ped_id.amount_total, ped_id.amount_paid,
                )

            # residual de centavo: joga no primeiro pagamento
            diff_res = round(ped_id.amount_total - ped_id.amount_paid, 2)
            if abs(diff_res) >= 0.01:
                pag = ped_id.payment_ids[:1]
                if pag:
                    pag.write({'amount': round(pag.amount + diff_res, 2)})
                    self._recalcula_totais(ped_id)
                _logger.warning(
                    "AJUSTE RESIDUAL pedido %s: diff=%s total=%s pago=%s",
                    ped_id.name, diff_res,
                    ped_id.amount_total, ped_id.amount_paid,
                )

            # conferencia
            total_odoo = round(ped_id.amount_total, 2)
            pago_odoo = round(ped_id.amount_paid, 2)
            alvo = round(float(ped.get('amount_return') or 0.0), 2)

            if abs(total_odoo - alvo) > 0.01:
                _logger.warning(
                    "DIVERGENCIA pedido %s: Odoo total=%s alvo=%s "
                    "(bruto=%s desc_itens=%s desc_forma=%s "
                    "| lines=%s amount_paid=%s)",
                    ped['name'], total_odoo, alvo,
                    ped.get('_bruto_total'),
                    ped.get('_desc_itens_total'),
                    ped.get('_desc_forma_total'),
                    [(l.name[:20], l.price_unit, l.qty, l.discount,
                      l.price_subtotal) for l in ped_id.lines],
                    pago_odoo,
                )

            # fecha o pedido
            if metodo_pag and metodo_pag.name[:2] != '4-' and falha_pag:
                if jrn and jrn.type in ('cash', 'bank'):
                    ped_id.action_pos_order_paid()
            elif not ped['statement_ids'] and round(ped_id.amount_total, 2) == 0.0:
                # Pedido 100% quitado via troca/devolução (sem pagamentos financeiros)
                ped_id.action_pos_order_paid()


            # a prazo -> cria fatura
            if metodo_pag and metodo_pag.name[:2] == '4-':
                ped_id.write({'to_invoice': True})
                move_vals = ped_id._prepare_invoice_vals()
                move_vals['invoice_origin'] = 'PDV/' + move_vals['invoice_origin']
                new_move = ped_id._create_invoice(move_vals)
                ped_id.write({'account_move': new_move.id, 'state': 'invoiced'})
                new_move.sudo().with_company(ped_id.company_id)._post()

            ped_id._create_order_picking()

        # -------- arquivo de retorno da sessao --------
        if ses:
            pedido_ses = self.env['pos.order'].search([
                ('session_id', '=', ses.id),
                ('config_id', '=', ses.config_id.id),
            ])
            pd = []
            for px in pedido_ses:
                pd.append({
                    'tipo': 'pedido',
                    'caixa': px.session_id.id,
                    'order_id': px.id,
                    'codmovimento': px.name,
                    'user_id': px.user_id.id,
                })
            with open(path_file_return, 'w') as tfile:
                for items in pd:
                    tfile.write('%s,' % items)

    def insere_devolucao_integracao(self):
        # arquivos = os.listdir(path_file)
        path_file = self._path_file()
        arquivos = fnmatch.filter(os.listdir(path_file), "dev_*.json")
        # para cada arquivo na pasta
        num_arq = 1
        for i in arquivos:
            nome_arq = i[:i.index('.')][4:]
            if num_arq == 50:
                continue
            num_arq += 1           
            # buscar pedido ja existe
            pick = self.env['stock.picking']
            picking = pick.search([('name', '=', nome_arq)])

            if picking:
                os.remove(path_file + '/' + i)
                continue
            f = open(path_file + '/' + i, mode="r")
            p = json.load(f)
            user_id = self.env['res.users'].browse([p['user_id']])
            # nome_busca = str(p['origin'])
            # dev = pick.sudo().search([
            #             ('origin', 'like', nome_busca)
            #         ]) 
            item = []
            vals = {}            
            for lines in p['move_lines']:
                line = lines[2]
                vals['origin'] = str(p['origin'])
                vals['name'] = nome_arq
                operacao = self.env['stock.picking.type'].sudo().search([
                    ('name', 'ilike', 'devolucao')
                ])
                prd = {}
                for tipo in operacao:
                    if tipo.warehouse_id.company_id.id == user_id.company_id.id:
                        # tipo_operacao = tipo
                        vals['picking_type_id'] = tipo.id
                        vals['location_id'] = tipo.default_location_src_id.id
                        vals['location_dest_id'] = tipo.default_location_dest_id.id
                        vals['note'] = p['motivo'] 
                        prd['location_id'] = tipo.default_location_src_id.id
                        prd['location_dest_id'] = tipo.default_location_dest_id.id
                prod = self.env['product.product'].search([('id', '=', line['product_code'])])
                if not prod:
                    prod = self.env['product.product'].search([('name', 'ilike', line['name'])], limit=1)
                if not prod:
                    print('Produto nao localizado: %s' %(line['name']))
                    continue
                prd['product_id'] =  prod.id
                qty = line['qty_done']
                if line['qty_done']<1.0:
                    qty = 1
                prd['product_uom_qty'] = qty
                prd['product_uom'] = prod.uom_id.id
                prd['quantity_done'] = line['qty_done'] 
                prd['name'] = line['name']               
                item.append((0, 0,prd))
                vals['move_ids_without_package'] = item

                pos = self.env['stock.picking']
                pick_ids = pos.sudo().create(vals)
                pick_ids.action_confirm()
                pick_ids.action_assign()            
                pick_ids.button_validate()

    def insere_sangria(self):
        path_file = self._path_file()
        arquivos = sorted(fnmatch.filter(os.listdir(path_file), "san_*.json"))
        # para cada arquivo na pasta
        num_arq = 1
        user_adic = []
        for i in arquivos:
            f = open(path_file + '/' + i, mode="r")
            lt = json.load(f)
            if 'user_id' not in lt:
                os.remove(path_file + '/' + i)
                continue
            # caixa = f"-{nome_arq[:6]}"
            caixa = f"-{lt['caixa']}"
            sg_obj = self.env['account.bank.statement.line']
        
            # vejo os diarios usados no PDV do Caixa aberto       
            #session = self.env['pos.session'].sudo().search([('name', 'ilike', caixa)])
            # TODO incluir no arquivo o user_id
            ses_config = self.get_pos_config(int(lt['user_id']))
            if not ses_config:
                # nao encontrou um pos_config para este usuario
                continue
            session = self.env['pos.session'].search([
                ('name', '=like', '%' + caixa),
                ('config_id', '=', ses_config.id),
            ])
            if not session:
                continue
            if session.state == 'closed':
                os.remove(path_file + '/' + i)
                continue
            # lista_st = []
            # for lt_st in session.statement_ids:
            #     lista_st.append(lt_st.id)

            motivo = lt['motivo']
            valor = lt['amount']
            cod_forma = lt['name']
            cod_venda = int(lt['cod_venda'])
            
            diario = '1-'
            if cod_venda == 2: 
                diario = motivo[:2]
            diario_obj = self.env['account.journal']    
            diario_id = diario_obj.search([
                ('company_id', '=', session.user_id.company_id.id),
                ('name', 'ilike', diario)])
            # verifica se ja foi feito
            #line = sg_obj.search([
            #    ('ref', '=', str(cod_forma)),
            #    ('statement_id', 'in', (lista_st)),
            #])
            ja_importou = self.env['account.bank.statement.line'].search([
                ('name', '=', str(cod_forma)+caixa)])
            if not ja_importou:
                arp = self.env['account.payment.register']
                arp.lanca_sangria_reforco(diario_id, caixa, valor, cod_forma, cod_venda, session.user_id.partner_id, motivo)
            else:
                os.remove(path_file + '/' + i)

    # for ses in a_session.browse(a_ses): 
    #     #cli_id = b_cliente.search([('name', '=', cli.name)])
    #     #print ('Codigo : %s , Nome : %s.' % (cli.id,cli.name))
    #     #print ('Codigo odoo 14 : %s ' % (cli_id)) 
        
    #     pedidos_10 = a_pedido.search([('session_id', '=', ses.id)])
    #     pSession = b_session.search([('name', 'ilike', ses.name )])
    #     pSession_id = 0
    #     if not len(pSession):
    #         vals = {}
    #         user = a_user.search([('name', '=', ses.user_id.name)])
    #         vals['user_id'] = user[0]
    #         vals['name'] = ses.name
    #         vals['config_id'] = ses.config_id.id
    #         vals['start_at'] = datetime.strftime(ses.start_at,'%Y-%m-%d %H:%M:%S')
    #         if ses.stop_at:
    #             vals['stop_at'] = datetime.strftime(ses.stop_at,'%Y-%m-%d %H:%M:%S')
    #             vals['state'] = 'closed'    
    #         pSession_id = b_session.create(vals)
    #         pSes = b_session.browse(pSession_id)
    #         pSes.write({'name': ses.name})
    #         #logger.info(f"Inserido a sessão : {ses.name}")
    #     if pSession_id:
    #         pedidos_14 = b_pedido.search([('session_id', '=', pSession_id), ('state', '!=', 'draft')])
    #         pSes = b_session.browse([pSession_id])
    #     else:
    #         pedidos_14 = b_pedido.search([('session_id', '=', pSession[0]), ('state', '!=', 'draft')])
    #         pSes = b_session.browse(pSession)
    #     vals_update = {}
    #     if ses.state != pSes.state:
    #         vals_update['state'] = ses.state
    #     if ses.stop_at != pSes.stop_at:
    #         vals_update['stop_at'] = datetime.strftime(ses.stop_at,'%Y-%m-%d %H:%M:%S')
    #     if len(vals_update):
    #         pSes.write(vals_update)
        

    #     if len(pedidos_10) == len(pedidos_14):
    #         continue
    #     #logger.info(f"Sessão : {ses.name}")
    #     if len(pSession):
    #         insere_pedido(pSes.id,ses.id)
    #         continue     

    #     #insere_pedido(pSession_id,ses.id)   
    
