from marshmallow import Schema, fields


class StudentSchema(Schema):
    id = fields.Int(dump_only=True)
    usn = fields.Str(required=True)
    full_name = fields.Str(required=True)
    email = fields.Email(allow_none=True)
    phone = fields.Str(allow_none=True)
    semester_id = fields.Int(load_only=True)
    batch_id = fields.Int(allow_none=True)
    gender = fields.Str(allow_none=True)
    date_of_birth = fields.Date(allow_none=True)
