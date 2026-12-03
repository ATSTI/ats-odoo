# from odoo import models


# class PosSession(models.Model):
#     _inherit = "pos.session"

#     def _loader_params_pos_config(self):
#         result = super()._loader_params_pos_config()

#         result['search_params']['fields'].extend([
#             'is_posbox',
#             'iface_electronic_scale',
#             'iface_print_via_proxy',
#             'iface_scan_via_proxy',
#             'iface_customer_facing_display_via_proxy',
#             'down_payment_product_id',
#             'iface_copy_done_order',
#             'iface_return_done_order',
#         ])

#         return result