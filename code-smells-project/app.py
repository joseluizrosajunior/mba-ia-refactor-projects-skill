"""Entry point (composition root) da API da Loja."""
import logging

from flask import Flask
from flask_cors import CORS

from src.config import settings
from src.database import close_db, init_db
from src.middlewares.error_handler import register_error_handlers
from src.views.routes import bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG
    CORS(app, origins=settings.CORS_ORIGINS)
    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)
    register_error_handlers(app)
    return app


app = create_app()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print(f"Rodando em http://localhost:{settings.PORT}")
    print("=" * 50)
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
