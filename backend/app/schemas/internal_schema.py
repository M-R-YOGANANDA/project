from marshmallow import Schema, fields


class InternalSchema(Schema):
    id = fields.Int(dump_only=True)
    semester_id = fields.Int(required=True)
    name = fields.Str(required=True)
    internal_type = fields.Str(required=True)
    max_marks = fields.Decimal(required=True, as_string=True)
    exam_date = fields.Date(allow_none=True)
