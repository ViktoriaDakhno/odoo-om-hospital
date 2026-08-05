from datetime import date
from odoo import api, fields, models
from odoo.exceptions import ValidationError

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
    state = fields.Selection([('draft', 'Draft'),('confirmed', 'Confirmed'),('ongoing', 'Ongoing'),('done', 'Done'),('cancel', 'Cancelled')],
                             default='draft', tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        print("odoo mates", vals_list)
        for vals in vals_list:
            if not vals.get("ref") or vals.get("ref") == "New":
                vals["ref"] = self.env["ir.sequence"].next_by_code("hospital.appointment")
                if vals.get('date_appointment') and vals.get('date_appointment') < str(fields.Date.today()):
                    raise ValidationError("You cannot book an appointment in the past!")
        return super().create(vals_list)

    def action_confirm(self):
        for rec in self:
            rec.state = 'confirmed'

    def action_ongoing(self):
        for rec in self:
            rec.state = 'ongoing'

    def action_done(self):
        for rec in self:
            rec.state = 'done'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def write(self, vals):
        for rec in self:
            if rec.state == 'done' and ('patient_id' in vals or 'doctor_id' in vals):
                raise ValidationError("Cannot change Patient or Doctor for a completed appointment!")
        return super(HospitalAppointment, self).write(vals)

    def unlink(self):
        for rec in self:
            if rec.state not in ['draft', 'cancel']:
                raise ValidationError("You can only delete Draft or Cancelled appointments!")
        return super(HospitalAppointment, self).unlink()