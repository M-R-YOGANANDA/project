from marshmallow import Schema, fields


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True)
    email = fields.Email(required=True)
    full_name = fields.Str(required=True)
    phone = fields.Str(allow_none=True)
    role = fields.Str(dump_only=True)
    department_id = fields.Int(allow_none=True)
