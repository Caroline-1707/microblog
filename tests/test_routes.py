from io import BytesIO

import pytest

from app import create_app, db
from app.models import Like, Tweet, User


@pytest.fixture
def app():
    app = create_app("app.config.TestConfig")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user(app):
    with app.app_context():
        user = User(name="UserOne", api_key="testkey")
        db.session.add(user)
        db.session.commit()
        yield user


@pytest.fixture
def tweet(app, user):
    with app.app_context():
        tweet = Tweet(tweet_data="Test tweet", user_id=user.id)
        db.session.add(tweet)
        db.session.commit()
        yield tweet


def test_create_tweet(client, user):
    response = client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "testkey"},
    )
    assert response.status_code == 201
    assert response.json == {"result": True, "tweet_id": 1}


def test_create_tweet_no_api_key(client):
    response = client.post(
        "/api/tweets", json={"tweet_data": "Test tweet", "tweet_media_ids": []}
    )
    assert response.status_code == 401
    assert response.json == {
        "result": False,
        "error_type": "Unauthorized",
        "error_message": "401 Unauthorized: API key is required",
    }


def test_create_tweet_invalid_data(client, user):
    response = client.post(
        "/api/tweets",
        json={"tweet_data": "", "tweet_media_ids": []},
        headers={"api-key": "testkey"},
    )
    assert response.status_code == 400
    assert response.json["result"] is False
    assert response.json["error_type"] == "BadRequest"


def test_get_tweets(client, user, tweet):
    response = client.get("/api/tweets", headers={"api-key": "testkey"})
    assert response.status_code == 200
    assert response.json["result"] is True
    assert len(response.json["tweets"]) >= 1
    assert response.json["tweets"][0]["tweet_data"] == "Test tweet"


def test_delete_tweet(client, user, tweet):
    response = client.delete(f"/api/tweets/{tweet.id}", headers={"api-key": "testkey"})
    assert response.status_code == 200
    assert response.json == {"result": True}


def test_delete_tweet_not_owner(client, app, user, tweet):
    with app.app_context():
        other_user = User(name="UserTwo", api_key="otherkey")
        db.session.add(other_user)
        db.session.commit()
        response = client.delete(
            f"/api/tweets/{tweet.id}", headers={"api-key": "otherkey"}
        )
        assert response.status_code == 403
        assert response.json["result"] is False
        assert response.json["error_type"] == "Forbidden"
        assert (
            response.json["error_message"]
            == "403 Forbidden: You can only delete your own tweets"
        )


def test_upload_media(client, user, app):
    with app.app_context():
        png_data = (
            b"\x89PNG\r\n\x1a\n"
            b"\x00\x00\x00\x0d"
            b"IHDR"
            b"\x00\x00\x00\x01"
            b"\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00"
            b"\x83\x70\x35\x78"
        )
        data = {"file": (BytesIO(png_data), "test.png")}
        response = client.post(
            "/api/medias",
            content_type="multipart/form-data",
            data=data,
            headers={"api-key": "testkey"},
        )
        assert response.status_code == 200
        assert response.json["result"] is True
        assert "media_id" in response.json


def test_upload_media_invalid_file(client, user):
    data = {"file": (BytesIO(b"fake data"), "test.txt")}
    response = client.post(
        "/api/medias",
        content_type="multipart/form-data",
        data=data,
        headers={"api-key": "testkey"},
    )
    assert response.status_code == 400
    assert response.json["result"] is False
    assert response.json["error_type"] == "BadRequest"
    assert response.json["error_message"] == "400 Bad Request: Invalid file"


def test_like_tweet(client, user, tweet):
    response = client.post(
        f"/api/tweets/{tweet.id}/likes", headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    assert response.json == {"result": True}


def test_like_tweet_already_liked(client, user, tweet, app):
    with app.app_context():
        like = Like(user_id=user.id, tweet_id=tweet.id)
        db.session.add(like)
        db.session.commit()
        response = client.post(
            f"/api/tweets/{tweet.id}/likes", headers={"api-key": "testkey"}
        )
        assert response.status_code == 400
        assert response.json["result"] is False
        assert response.json["error_type"] == "BadRequest"
        assert response.json["error_message"] == "400 Bad Request: Already liked"


def test_unlike_tweet(client, user, tweet, app):
    with app.app_context():
        like = Like(user_id=user.id, tweet_id=tweet.id)
        db.session.add(like)
        db.session.commit()
    response = client.delete(
        f"/api/tweets/{tweet.id}/likes", headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    assert response.json == {"result": True}


def test_get_user_me(client, user):
    response = client.get("/api/users/me", headers={"api-key": "testkey"})
    assert response.status_code == 200
    assert response.json["result"] is True
    assert response.json["user"]["name"] == "UserOne"


def test_get_user_by_id(client, user):
    response = client.get(f"/api/users/{user.id}", headers={"api-key": "testkey"})
    assert response.status_code == 200
    assert response.json["result"] is True
    assert response.json["user"]["name"] == "UserOne"


def test_follow_user(client, user, app):
    with app.app_context():
        other_user = User(name="UserTwo", api_key="otherkey")
        db.session.add(other_user)
        db.session.commit()
        response = client.post(
            f"/api/users/{other_user.id}/follow", headers={"api-key": "testkey"}
        )
        assert response.status_code == 200
        assert response.json == {"result": True}


def test_unfollow_user(client, user, app):
    with app.app_context():
        user = User.query.get(user.id)
        other_user = User(name="UserTwo", api_key="otherkey")
        db.session.add(other_user)
        db.session.commit()
        user.following.append(other_user)
        db.session.commit()
        response = client.delete(
            f"/api/users/{other_user.id}/follow", headers={"api-key": "testkey"}
        )
        assert response.status_code == 200
        assert response.json["result"] is True
        db.session.refresh(user)
        assert other_user not in user.following
