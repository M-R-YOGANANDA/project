from marshmallow import Schema, fields


class IAMarksSchema(Schema):
    student_id = fields.Int(required=True)
    marks_obtained = fields.Decimal(required=True, as_string=True)
