from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect, CSRFError

from config import Config

csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    Config.validate()

    csrf.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return render_template(
            "csrf_error.html",
            reason="Jeton CSRF manquant ou invalide."
        ), 400
    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'; "
            "form-action 'self'"
        )

        return response

    return app
