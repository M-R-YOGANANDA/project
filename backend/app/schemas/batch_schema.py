from marshmallow import Schema, fields


class BatchSchema(Schema):
    id = fields.Int(dump_only=True)
    semester_id = fields.Int(required=True)
    batch_name = fields.Str(required=True)
