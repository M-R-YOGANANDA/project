from marshmallow import Schema, fields


class CourseSchema(Schema):
    id = fields.Int(dump_only=True)
    semester_id = fields.Int(required=True)
    course_code = fields.Str(required=True)
    course_name = fields.Str(required=True)
    credits = fields.Int()
    staff_user_id = fields.Int(allow_none=True)
