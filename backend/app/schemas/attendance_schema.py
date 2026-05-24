from marshmallow import Schema, fields


class AttendanceWindowSchema(Schema):
    id = fields.Int(dump_only=True)
    course_id = fields.Int(required=True)
    semester_id = fields.Int(required=True)
    batch_id = fields.Int(allow_none=True)
    window_date = fields.Date(required=True)


class AttendanceRecordSchema(Schema):
    student_id = fields.Int(required=True)
    status = fields.Str(required=True)
