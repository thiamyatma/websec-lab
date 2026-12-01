
import uuid

import pytest

from werkzeug.security import generate_password_hash

from app import create_app
from app.database import get_connection


@pytest.fixture
def app():
    """
    Crée une instance Flask configurée pour les tests.
    """

    application = create_app()

    application.config.update({
        "TESTING": True,
    })

    yield application


@pytest.fixture
def client(app):
    """
    Fournit un client HTTP pour simuler
    les requêtes GET et POST.
    """

    return app.test_client()


@pytest.fixture
def existing_user():
    """
    Crée un utilisateur temporaire dans MariaDB.

    Cet utilisateur sert à tester les contraintes UNIQUE
    sur username et email.

    Il est supprimé après chaque test.
    """

    # Générer un identifiant aléatoire pour éviter les collisions.
    suffix = uuid.uuid4().hex[:12]

    username = f"it_{suffix}"
    email = f"it_{suffix}@example.com"

    connection = get_connection()

    try:
        # Insérer un utilisateur temporaire.
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users
                (username, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (
                    username,
                    email,
                    generate_password_hash(
                        "TemporaryPassword123!",
                        method="scrypt"
                    )
                )
            )

        connection.commit()

    finally:
        connection.close()

    # Fournir les données au test.
    try:
        yield {
            "username": username,
            "email": email,
        }

    finally:
        # Supprimer uniquement l'utilisateur créé par cette fixture.
        cleanup_connection = get_connection()

        try:
            with cleanup_connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM users
                    WHERE username = %s AND email = %s
                    """,
                    (username, email)
                )

            cleanup_connection.commit()

        finally:
            cleanup_connection.close()
