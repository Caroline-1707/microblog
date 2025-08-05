import logging
import os

from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_swagger_ui import get_swaggerui_blueprint

db = SQLAlchemy()


def create_app(config_class="app.config.Config"):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
        static_url_path="/static",
    )
    app.config.from_object(config_class)

    logging.basicConfig(level=logging.DEBUG)

    db.init_app(app)

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    _setup_swagger(app)

    with app.app_context():
        _initialize_database(app)

    from app import routes

    app.register_blueprint(routes.bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/js/<path:filename>")
    def serve_js(filename):
        return send_from_directory(os.path.join(app.static_folder, "js"), filename)

    @app.route("/css/<path:filename>")
    def serve_css(filename):
        return send_from_directory(os.path.join(app.static_folder, "css"), filename)

    @app.route("/login")
    def serve_login_page():
        return send_from_directory(app.template_folder, "index.html")

    return app


def _setup_swagger(app):
    SWAGGER_URL = "/api/docs"
    API_URL = "/static/swagger.json"
    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL, API_URL, config={"app_name": "Microblog API"}
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)


def _initialize_database(app):
    from sqlalchemy import inspect

    from app.models import Tweet, User

    try:
        db.create_all()

        inspector = inspect(db.engine)
        required_tables = {User.__tablename__, Tweet.__tablename__}
        existing_tables = set(inspector.get_table_names())

        if not required_tables.issubset(existing_tables):
            missing = required_tables - existing_tables
            raise RuntimeError(f"Missing tables: {missing}")

        if app.config.get("CREATE_DEMO_DATA", False) and not User.query.first():
            _create_demo_data(app)

    except Exception as e:
        app.logger.error(f"Database initialization failed: {str(e)}")
        raise


def _create_demo_data(app):
    from app.models import Tweet, User

    users = [
        User(name="Maria", api_key="maria123"),
        User(name="Mario", api_key="mario456"),
        User(name="Catherine", api_key="catherine789"),
    ]

    users[0].tweets.append(Tweet(tweet_data="My first tweet!"))
    users[1].tweets.append(Tweet(tweet_data="Hello, world!"))

    users[0].following.append(users[1])
    users[1].following.append(users[2])

    db.session.add_all(users)
    db.session.commit()
    app.logger.info("Demo data created successfully")
