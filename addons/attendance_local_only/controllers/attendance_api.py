from odoo import http, fields
from odoo.http import request
import json
from datetime import datetime
import base64

class AttendanceApi(http.Controller):

    # ===================== LOGIN =====================
    @http.route('/api/attendance/login', type='json', auth='none', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        try:
            data = json.loads(request.httprequest.data.decode()) if request.httprequest.data else kwargs
        except Exception:
            data = kwargs

        login_input = data.get('username') or data.get('login')
        password = data.get('password')

        if not login_input or not password:
            return {'status': 'error', 'message': 'Username/email and password are required'}

        try:
            uid = request.session.authenticate(
                request.env.cr.dbname,
                login=login_input,
                password=password
            )
        except:
            return {'status': 'error', 'message': 'Invalid credentials'}

        if not uid:
            return {'status': 'error', 'message': 'Invalid credentials'}

        user = request.env['res.users'].browse(uid)

        # تحويل الصورة إلى Base64 بشكل صحيح
        user_image_base64 = base64.b64encode(user.image_1920).decode('utf-8') if user.image_1920 else None

        return {
            'status': 'success',
            'user_id': uid,
            'username': user.name,
            'user_image': user_image_base64,
            'message': 'Logged in successfully'
        }

    # ===================== CHECK IN / OUT =====================
    @http.route('/api/attendance/check', type='json', auth='none', methods=['POST'], csrf=False)
    def check_in_out(self, **kwargs):
        try:
            data = json.loads(request.httprequest.data.decode()) if request.httprequest.data else kwargs
        except Exception:
            data = kwargs

        login_input = data.get('username') or data.get('login')
        password = data.get('password')
        action = data.get('action')

        if not login_input or not password:
            return {'status': 'error', 'message': 'Username/email and password are required'}

        try:
            uid = request.session.authenticate(
                request.env.cr.dbname,
                login=login_input,
                password=password
            )
        except:
            return {'status': 'error', 'message': 'Invalid credentials'}

        if not uid:
            return {'status': 'error', 'message': 'Invalid credentials'}

        user = request.env['res.users'].browse(uid)
        if not user.employee_ids:
            return {'status': 'error', 'message': 'User has no associated employee'}

        employee = user.employee_ids[0]

        # ===================== CHECK IN =====================
        if action == 'in':
            open_attendance = request.env['hr.attendance'].sudo().search([
                ('employee_id', '=', employee.id),
                ('check_out', '=', False)
            ], limit=1)

            if open_attendance:
                return {'status': 'error', 'message': 'You are already checked in'}

            request.env['hr.attendance'].sudo().create({
                'employee_id': employee.id,
                'check_in': fields.Datetime.now(),
            })

        # ===================== CHECK OUT =====================
        elif action == 'out':
            open_attendance = request.env['hr.attendance'].sudo().search([
                ('employee_id', '=', employee.id),
                ('check_out', '=', False)
            ], limit=1)

            if not open_attendance:
                return {'status': 'error', 'message': 'No active check-in found'}

            open_attendance.write({
                'check_out': fields.Datetime.now()
            })

        # ===================== STATUS & HOURS =====================
        last_check_in = request.env['hr.attendance'].sudo().search(
            [('employee_id', '=', employee.id), ('check_in', '!=', False)],
            order='check_in desc',
            limit=1
        )

        last_check_out = request.env['hr.attendance'].sudo().search(
            [('employee_id', '=', employee.id), ('check_out', '!=', False)],
            order='check_out desc',
            limit=1
        )

        open_attendance = request.env['hr.attendance'].sudo().search([
            ('employee_id', '=', employee.id),
            ('check_out', '=', False)
        ], limit=1)

        if open_attendance:
            attendance_status = 'checked_in'
            work_hours = (
                fields.Datetime.now() - open_attendance.check_in
            ).total_seconds() / 3600
        else:
            attendance_status = 'checked_out'
            if last_check_in and last_check_out:
                work_hours = (
                    last_check_out.check_out - last_check_in.check_in
                ).total_seconds() / 3600
            else:
                work_hours = 0.0

        # ===================== ATTENDANCE LOG =====================
        attendance_records = request.env['hr.attendance'].sudo().search(
            [('employee_id', '=', employee.id)],
            order='check_in desc',
            limit=30
        )

        attendance_log = []

        for att in attendance_records:
            if att.check_in:
                attendance_log.append({
                    'action': 'check_in',
                    'datetime': att.check_in.strftime('%Y-%m-%d %H:%M:%S')
                })
            if att.check_out:
                attendance_log.append({
                    'action': 'check_out',
                    'datetime': att.check_out.strftime('%Y-%m-%d %H:%M:%S')
                })

        # ===================== RESPONSE =====================
        user_image_base64 = base64.b64encode(user.image_1920).decode('utf-8') if user.image_1920 else None

        return {
            'status': 'success',
            'message': f'Checked {action} successfully',
            'employee_name': employee.name,
            'username': user.name,
            'user_image': user_image_base64,
            'attendance_status': attendance_status,
            'last_check_in': str(last_check_in.check_in) if last_check_in else None,
            'last_check_out': str(last_check_out.check_out) if last_check_out else None,
            'work_hours': round(work_hours, 2),
            'attendance_log': attendance_log
        }
