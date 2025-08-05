from marshmallow import Schema, fields, validate


class MediaSchema(Schema):
    id = fields.Int(dump_only=True)
    filename = fields.Str(dump_only=True)


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)


class TweetSchema(Schema):
    id = fields.Int(dump_only=True)
    tweet_data = fields.Str(required=True, validate=validate.Length(min=1, max=280))
    tweet_media_ids = fields.List(fields.Int(), load_only=True)
    attachments = fields.List(fields.Str(), dump_only=True)
    author = fields.Nested(UserSchema, dump_only=True)
    likes = fields.List(fields.Nested(UserSchema), dump_only=True)


class LikeSchema(Schema):
    result = fields.Bool(dump_only=True)


class FollowSchema(Schema):
    result = fields.Bool(dump_only=True)


class ErrorSchema(Schema):
    result = fields.Bool(dump_only=True)
    error_type = fields.Str(dump_only=True)
    error_message = fields.Str(dump_only=True)
