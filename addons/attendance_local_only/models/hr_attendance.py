from odoo import models, api, fields

class HrAttendance(models.Model):
    _inherit = 'hr.attendance'

    @api.model_create_multi
    def create(self, vals_list):
        # فقط ننشئ الحضور بدون أي شرط IP
        return super().create(vals_list)
