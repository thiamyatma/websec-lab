
import logging

from flask import Blueprint, render_template, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from pymysql.err import IntegrityError, MySQLError

from app.forms import RegistrationForm
from app.database import get_connection

main = Blueprint("main", __name__)

logger = logging.getLogger(__name__)


@main.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@main.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    response_status = 200

    if form.validate_on_submit():

        username = form.username.data.strip()
        email = form.email.data.strip().lower()

        password_hash = generate_password_hash(
            form.password.data,
            method="scrypt"
        )

        connection = None

        try:
            connection = get_connection()

            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users
                    (username, email, password_hash)
                    VALUES (%s, %s, %s)
                    """,
                    (username, email, password_hash)
                )

            connection.commit()

            flash("Compte créé avec succès.", "success")
            return redirect(url_for("main.register"))

        except IntegrityError:
            if connection is not None:
                try:
                    connection.rollback()
                except MySQLError:
                    logger.exception("Échec du rollback MariaDB.")

            flash(
                "Ce nom d'utilisateur ou cette adresse e-mail existe déjà.",
                "error"
            )

        except MySQLError:
            logger.exception(
                "Erreur MariaDB lors de la création du compte."
            )

            if connection is not None:
                try:
                    connection.rollback()
                except MySQLError:
                    logger.exception("Échec du rollback MariaDB.")

            response_status = 503

            flash(
                "Une erreur technique est survenue. Réessaie plus tard.",
                "error"
            )

        except Exception:
            logger.exception(
                "Erreur interne lors de la création du compte."
            )

            if connection is not None:
                try:
                    connection.rollback()
                except MySQLError:
                    logger.exception("Échec du rollback MariaDB.")

            response_status = 500

            flash(
                "Une erreur interne est survenue. Réessaie plus tard.",
                "error"
            )

        finally:
            if connection is not None:
                try:
                    connection.close()
                except MySQLError:
                    logger.exception(
                        "Échec de fermeture de la connexion MariaDB."
                    )

    return render_template(
        "register.html",
        form=form
    ), response_status
