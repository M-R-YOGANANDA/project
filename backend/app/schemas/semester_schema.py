from marshmallow import Schema, fields


class SemesterSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    sem_number = fields.Int(required=True)
    academic_year = fields.Str(required=True)
    is_active = fields.Bool()
