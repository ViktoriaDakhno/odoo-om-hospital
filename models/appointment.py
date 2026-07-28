from datetime import date
from odoo import api, fields, models

class HospitalAppointment(models.Model):
    _name = 'hospital.appointment'
    _inherit = ['mail.thread']
    _description = "Hospital Appointment"
    _rec_name = "patient_id"

    ref = fields.Char(string="Reference", defalt="New")
    patient_id = fields.Many2one('hospital.patient', string='Patient', tracking=True)
    date_appointment = fields.Date(string='Date', tracking=True)
    doctor_id = fields.Many2one('hospital.doctor', string='Doctor', tracking=True)
    note = fields.Text(string='Note')

    @api.model_create_multi
    def create(self, vals_list):
        print("odoo mates", vals_list)
        for vals in vals_list:
            if not vals.get("ref") or vals.get("ref") == "New":
                vals["ref"] = self.env["ir.sequence"].next_by_code("hospital.appointment")
        return super().create(vals_list)