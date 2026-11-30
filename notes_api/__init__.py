from flask import Flask

from .config import load_config
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(load_config() if test_config is None else test_config)
    app.register_blueprint(bp)
    return app
