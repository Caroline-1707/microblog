from datetime import datetime

from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    api_key = db.Column(db.String(100), unique=True, nullable=False)

    tweets = db.relationship(
        "Tweet", backref="author", lazy=True, cascade="all, delete-orphan"
    )
    likes = db.relationship(
        "Like", backref="user", lazy=True, cascade="all, delete-orphan"
    )
    media = db.relationship(
        "Media", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    following = db.relationship(
        "User",
        secondary="followers",
        primaryjoin="User.id==followers.c.follower_id",
        secondaryjoin="User.id==followers.c.followed_id",
        backref=db.backref("followers", lazy="dynamic"),
        lazy="dynamic",
    )


class Tweet(db.Model):
    __tablename__ = "tweets"

    id = db.Column(db.Integer, primary_key=True)
    tweet_data = db.Column(db.String(280), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    likes = db.relationship(
        "Like", backref="tweet", lazy=True, cascade="all, delete-orphan"
    )
    media = db.relationship(
        "Media", backref="tweet", lazy=True, cascade="all, delete-orphan"
    )


class Like(db.Model):
    __tablename__ = "likes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey("tweets.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "tweet_id", name="unique_like"),)


class Media(db.Model):
    __tablename__ = "media"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey("tweets.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)


followers = db.Table(
    "followers",
    db.Column("follower_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("followed_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)
