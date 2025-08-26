from flask import Flask
from .models import db, register_jinja_filters
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    register_jinja_filters(app)

    from .routes.links import bp as links_bp
    app.register_blueprint(links_bp)

    # Cria as tabelas na primeira execução
    with app.app_context():
        db.create_all()

    return app
