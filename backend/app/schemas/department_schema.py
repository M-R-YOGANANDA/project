from marshmallow import Schema, fields


class DepartmentSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    code = fields.Str(required=True)
    is_active = fields.Bool()
