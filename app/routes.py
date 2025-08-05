import os
from functools import wraps

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from werkzeug.exceptions import BadRequest, Forbidden, NotFound, Unauthorized

from app.schemas import (
    ErrorSchema,
    FollowSchema,
    LikeSchema,
    MediaSchema,
    TweetSchema,
    UserSchema,
)
from app.services import LikeService, MediaService, TweetService, UserService

bp = Blueprint("api", __name__, url_prefix="/api")

tweet_schema = TweetSchema()
tweets_schema = TweetSchema(many=True)
media_schema = MediaSchema()
user_schema = UserSchema()
like_schema = LikeSchema()
follow_schema = FollowSchema()
error_schema = ErrorSchema()


def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = (
            request.headers.get("api-key")
            or request.headers.get("API-KEY")
            or request.headers.get("Api-Key")
        )
        if not api_key:
            raise Unauthorized("API key is required")

        user = UserService.get_user_by_api_key(api_key)
        if not user:
            raise Unauthorized("Invalid API key")

        return f(user, *args, **kwargs)

    return decorated_function


@bp.errorhandler(NotFound)
@bp.errorhandler(Unauthorized)
@bp.errorhandler(BadRequest)
def handle_error(e):
    response = {
        "result": False,
        "error_type": e.__class__.__name__,
        "error_message": str(e),
    }
    return jsonify(response), e.code if hasattr(e, "code") else 400


@bp.route("/static/<path:filename>")
def static_files(filename):
    static_folder = os.path.join(current_app.root_path, "..", "static")
    return send_from_directory(static_folder, filename)


@bp.route("/", defaults={"path": ""})
@bp.route("/<path:path>")
def frontend(path):
    return send_from_directory(current_app.template_folder, "index.html")


@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or "api_key" not in data:
        raise BadRequest("API key is required")

    user = UserService.get_user_by_api_key(data["api_key"])
    if not user:
        raise Unauthorized("Invalid API key")

    return jsonify(
        {
            "result": True,
            "user": {"id": user.id, "name": user.name, "api_key": user.api_key},
        }
    )


@bp.route("/users/me", methods=["GET"])
@require_api_key
def get_current_user_profile(user):
    return jsonify(
        {
            "result": True,
            "user": {
                "id": user.id,
                "name": user.name,
                "followers": [{"id": f.id, "name": f.name} for f in user.followers],
                "following": [{"id": f.id, "name": f.name} for f in user.following],
            },
        }
    )


@bp.route("/users/<int:user_id>", methods=["GET"])
@require_api_key
def get_user_profile(user, user_id):
    target_user = UserService.get_user_profile(user_id)
    return jsonify(
        {
            "result": True,
            "user": {
                "id": target_user.id,
                "name": target_user.name,
                "followers": [
                    {"id": f.id, "name": f.name} for f in target_user.followers
                ],
                "following": [
                    {"id": f.id, "name": f.name} for f in target_user.following
                ],
            },
        }
    )


@bp.route("/users/<int:user_id>/follow", methods=["POST"])
@require_api_key
def follow_user(user, user_id):
    if not UserService.follow_user(user.id, user_id):
        raise BadRequest("Already following")
    return jsonify({"result": True})


@bp.route("/users/<int:user_id>/follow", methods=["DELETE"])
@require_api_key
def unfollow_user(user, user_id):
    if not UserService.unfollow_user(user.id, user_id):
        raise BadRequest("Not following")
    return jsonify({"result": True})


@bp.route("/tweets", methods=["POST"])
@require_api_key
def create_tweet(user):
    data = request.get_json()
    errors = tweet_schema.validate(data)
    if errors:
        raise BadRequest(errors)

    tweet = TweetService.create_tweet(
        user_id=user.id,
        tweet_data=data["tweet_data"],
        media_ids=data.get("tweet_media_ids", []),
    )
    return jsonify({"result": True, "tweet_id": tweet.id}), 201


@bp.route("/tweets/<int:tweet_id>", methods=["DELETE"])
@require_api_key
def delete_tweet(user, tweet_id):
    try:
        TweetService.delete_tweet(tweet_id, user.id)
        return jsonify({"result": True}), 200
    except NotFound:
        return (
            jsonify(
                {
                    "result": False,
                    "error_type": "NotFound",
                    "error_message": "Tweet not found",
                }
            ),
            404,
        )
    except Forbidden as e:
        return (
            jsonify(
                {"result": False, "error_type": "Forbidden", "error_message": str(e)}
            ),
            403,
        )
    except Exception as e:
        return (
            jsonify(
                {
                    "result": False,
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                }
            ),
            400,
        )


@bp.route("/tweets", methods=["GET"])
@require_api_key
def get_tweets(user):
    tweets = TweetService.get_user_feed(user.id)
    result = []
    for tweet in tweets:
        tweet_data = tweet_schema.dump(tweet)
        tweet_data["attachments"] = [f"/static/media/{m.filename}" for m in tweet.media]
        result.append(tweet_data)
    return jsonify({"result": True, "tweets": result})


@bp.route("/tweets/<int:tweet_id>/likes", methods=["POST"])
@require_api_key
def like_tweet(user, tweet_id):
    if not LikeService.like_tweet(user.id, tweet_id):
        raise BadRequest("Already liked")
    return jsonify({"result": True})


@bp.route("/tweets/<int:tweet_id>/likes", methods=["DELETE"])
@require_api_key
def unlike_tweet(user, tweet_id):
    if not LikeService.unlike_tweet(user.id, tweet_id):
        raise BadRequest("Not liked yet")
    return jsonify({"result": True})


@bp.route("/medias", methods=["POST"])
@require_api_key
def upload_media(user):
    if "file" not in request.files:
        raise BadRequest("No file part")

    file = request.files["file"]
    if not file:
        raise BadRequest("No selected file")

    media = MediaService.upload_file(file, user.id)
    if not media:
        raise BadRequest("Invalid file")

    return jsonify({"result": True, "media_id": media.id})
