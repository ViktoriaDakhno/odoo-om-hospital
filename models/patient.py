import datetime
from datetime import date
from odoo import api, fields, models
from odoo.exceptions import ValidationError

class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _inherit = ['mail.thread']
    _description = "Patient Record"

    name = fields.Char(string="Patient name", required=True, tracking=True)
    date_of_birth = fields.Date(string="Date of Birth", tracking=True)
    age = fields.Integer(string="Age", compute='_compute_age')
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string="Gender")
    weight = fields.Float(string="Weight")
    height = fields.Float(string="Height")
    is_discharged = fields.Boolean(
        string="Discharged?",
        default=False,
        help="Check the box if the patient has completed treatment, been discharged, and left the hospital."
    )
    story = fields.Text(string="Story", tracking=True)

    doctor_id = fields.Many2one(
        comodel_name="hospital.doctor",
        string="General Practitioner",
    )

    symptom_ids = fields.Many2many(
        comodel_name="hospital.symptom",
        string="Symptoms",
    )
    tag_ids=fields.Many2many(
        comodel_name="patient.tag",
        string="Tags",
    )
    @api.depends('date_of_birth')
    def _compute_age(self):
        for rec in self:
            if rec.date_of_birth:
                today = date.today()
                rec.age = today.year - rec.date_of_birth.year - ((today.month, today.day) < (rec.date_of_birth.month, rec.date_of_birth.day))
            else:
                rec.age = 0

    @api.model_create_multi
    def create(self, vals_list):
        for val in vals_list:
            if not val.get('story'):
                val['story'] = f'New patient registered on {datetime.now().strftime("%m/%d/%Y")}'
        records = super(HospitalPatient, self).create(vals_list)
        return records

    def write(self, vals):
        for record in self:
            if record.is_discharged and 'doctor_id' in vals:
                raise ValidationError("Cannot change doctor for a discharged patient!")
        return super(HospitalPatient, self).write(vals)

    def unlink(self):
        for record in self:
            if not record.is_discharged:
                raise ValidationError("You can only delete discharged patients.")
            return super(HospitalPatient, self).unlink()

