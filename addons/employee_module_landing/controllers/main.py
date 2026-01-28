from odoo import http
from odoo.http import request

class EmployeeLanding(http.Controller):

    @http.route('/employee/landing', auth='user', website=True)
    def employee_landing(self, **kw):
        user = request.env.user
        groups = user.groups_id.mapped('name')

        return request.render(
            'employee_module_landing.landing_page',
            {
                'user': user,
                'groups': groups,
            }
        )
