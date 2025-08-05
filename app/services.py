import os
from datetime import datetime

import magic
from flask import current_app
from werkzeug.exceptions import Forbidden
from werkzeug.utils import secure_filename

from app import db
from app.models import Like, Media, Tweet, User


class UserService:
    @staticmethod
    def get_user_by_api_key(api_key):
        if not api_key:
            return None
        return User.query.filter_by(api_key=api_key).first()

    @staticmethod
    def get_user_profile(user_id):
        user = User.query.get_or_404(user_id)
        return user

    @staticmethod
    def follow_user(follower_id, followed_id):
        follower = User.query.get_or_404(follower_id)
        followed = User.query.get_or_404(followed_id)

        if follower in followed.followers:
            return False

        followed.followers.append(follower)
        db.session.commit()
        return True

    @staticmethod
    def unfollow_user(follower_id, followed_id):
        follower = User.query.get_or_404(follower_id)
        followed = User.query.get_or_404(followed_id)

        if follower not in followed.followers:
            return False

        followed.followers.remove(follower)
        db.session.commit()
        return True


class TweetService:
    @staticmethod
    def create_tweet(user_id, tweet_data, media_ids=None):
        tweet = Tweet(tweet_data=tweet_data, user_id=user_id)
        db.session.add(tweet)
        db.session.flush()

        if media_ids:
            for media_id in media_ids:
                media = Media.query.get(media_id)
                if media and media.tweet_id is None:
                    media.tweet_id = tweet.id

        db.session.commit()
        return tweet

    @staticmethod
    def delete_tweet(tweet_id, user_id):
        tweet = Tweet.query.get_or_404(tweet_id)
        if tweet.user_id != user_id:
            raise Forbidden("You can only delete your own tweets")
        db.session.delete(tweet)
        db.session.commit()
        return True

    @staticmethod
    def get_user_feed(user_id):
        user = User.query.get_or_404(user_id)
        following_ids = [u.id for u in user.following] + [user_id]

        tweets = (
            db.session.query(Tweet)
            .filter(Tweet.user_id.in_(following_ids))
            .outerjoin(Like)
            .group_by(Tweet.id)
            .order_by(db.func.count(Like.id).desc(), Tweet.created_at.desc())
            .all()
        )

        return tweets


class LikeService:
    @staticmethod
    def like_tweet(user_id, tweet_id):
        existing_like = Like.query.filter_by(user_id=user_id, tweet_id=tweet_id).first()
        if existing_like:
            return False

        like = Like(user_id=user_id, tweet_id=tweet_id)
        db.session.add(like)
        db.session.commit()
        return True

    @staticmethod
    def unlike_tweet(user_id, tweet_id):
        like = Like.query.filter_by(user_id=user_id, tweet_id=tweet_id).first()
        if not like:
            return False

        db.session.delete(like)
        db.session.commit()
        return True


class MediaService:
    @staticmethod
    def allowed_file(filename):
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower()
            in current_app.config["ALLOWED_EXTENSIONS"]
        )

    @staticmethod
    def upload_file(file, user_id):
        if not file or file.filename == "":
            return None

        if not MediaService.allowed_file(file.filename):
            return None

        file.seek(0)
        file_type = magic.from_buffer(file.read(1024), mime=True)
        if not file_type.startswith("image/"):
            return None

        filename = secure_filename(file.filename)
        unique_filename = f"{datetime.now().timestamp()}_{filename}"
        file_path = os.path.join(current_app.config["MEDIA_FOLDER"], unique_filename)

        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        file.seek(0)
        file.save(file_path)

        media = Media(filename=unique_filename, user_id=user_id)
        db.session.add(media)
        db.session.commit()

        return media
