import os
from io import BytesIO

import pytest
from werkzeug.datastructures import FileStorage

from app import create_app, db
from app.models import Media, User
from app.services import MediaService, TweetService, UserService


@pytest.fixture
def app():
    app = create_app("app.config.TestConfig")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def user(app):
    with app.app_context():
        user = User(name="UserOne", api_key="testkey")
        db.session.add(user)
        db.session.commit()
        yield user


def test_create_tweet(app, user):
    with app.app_context():
        tweet = TweetService.create_tweet(
            user_id=user.id, tweet_data="Test tweet", media_ids=[]
        )
        assert tweet is not None
        assert tweet.tweet_data == "Test tweet"
        assert tweet.user_id == user.id
        assert len(tweet.media) == 0


def test_create_tweet_with_media(app, user):
    with app.app_context():
        media = Media(filename="test.png", user_id=user.id)
        db.session.add(media)
        db.session.commit()
        tweet = TweetService.create_tweet(
            user_id=user.id, tweet_data="Test tweet", media_ids=[media.id]
        )
        assert tweet is not None
        assert len(tweet.media) == 1
        assert tweet.media[0].filename == "test.png"


def test_upload_file(app, user):
    with app.app_context():
        os.makedirs(app.config["MEDIA_FOLDER"], exist_ok=True)
        png_data = (
            b"\x89PNG\r\n\x1a\n"
            b"\x00\x00\x00\x0d"
            b"IHDR"
            b"\x00\x00\x00\x01"
            b"\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00"
            b"\x83\x70\x35\x78"
        )
        file = FileStorage(
            stream=BytesIO(png_data), filename="test.png", content_type="image/png"
        )
        media = MediaService.upload_file(file, user.id)
        assert media is not None
        assert media.filename.endswith("test.png")
        assert media.user_id == user.id
        assert os.path.exists(os.path.join(app.config["MEDIA_FOLDER"], media.filename))


def test_upload_file_invalid_extension(app, user):
    with app.app_context():
        file = BytesIO(b"fake data")
        file.filename = "test.txt"
        media = MediaService.upload_file(file, user.id)
        assert media is None


def test_get_user_by_api_key(app, user):
    with app.app_context():
        retrieved_user = UserService.get_user_by_api_key("testkey")
        assert retrieved_user is not None
        assert retrieved_user.name == "UserOne"


def test_get_user_by_api_key_invalid(app):
    with app.app_context():
        retrieved_user = UserService.get_user_by_api_key("invalid")
        assert retrieved_user is None
