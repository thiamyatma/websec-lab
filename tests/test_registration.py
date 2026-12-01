
import re
from html import unescape

def test_register_page_returns_200(client):
    response = client.get("/register")

    assert response.status_code == 200


def test_register_without_csrf_token_is_rejected(client):
    response = client.post(
        "/register",
        data={
            "username": "pytest_user",
            "email": "pytest@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!",
        },
    )

    assert response.status_code == 400


def test_register_with_invalid_data_does_not_create_account(client):
    # Récupération du formulaire et du jeton CSRF
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None, "Jeton CSRF introuvable dans le formulaire"

    csrf_token = match.group(1)

    # Soumission avec un jeton valide, mais des données invalides
    response = client.post(
        "/register",
        data={
            "csrf_token": csrf_token,
            "username": "ab",
            "email": "email-invalide",
            "password": "court",
            "confirm_password": "different",
        },
    )

    assert response.status_code == 200

from unittest.mock import patch
import pymysql


def test_database_error_returns_503(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    csrf_token = match.group(1)

    with patch(
        "app.routes.get_connection",
        side_effect=pymysql.err.OperationalError(
            2003,
            "Simulated database failure"
        )
    ):
        response = client.post(
            "/register",
            data={
                "csrf_token": csrf_token,
                "username": "db_failure_test",
                "email": "dbfailure@example.com",
                "password": "TestPassword123!",
                "confirm_password": "TestPassword123!",
            },
        )

    assert response.status_code == 503
    assert b"Une erreur technique est survenue" in response.data

def test_unexpected_error_returns_500(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    csrf_token = match.group(1)

    with patch(
        "app.routes.get_connection",
        side_effect=RuntimeError("Simulated internal error")
    ):
        response = client.post(
            "/register",
            data={
                "csrf_token": csrf_token,
                "username": "internal_error_test",
                "email": "internalerror@example.com",
                "password": "TestPassword123!",
                "confirm_password": "TestPassword123!",
            },
        )

    assert response.status_code == 500
    assert b"Une erreur interne est survenue" in response.data
    assert b"Simulated internal error" not in response.data

def test_registration_uses_parameterized_sql(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None
    csrf_token = match.group(1)

    with patch("app.routes.get_connection") as mock_connection:
        connection = mock_connection.return_value
        cursor = connection.cursor.return_value.__enter__.return_value

        response = client.post(
            "/register",
            data={
                "csrf_token": csrf_token,
                "username": "sql_test_user",
                "email": "sqltest@example.com",
                "password": "TestPassword123!",
                "confirm_password": "TestPassword123!",
            },
        )

    assert response.status_code == 302

    executed_query = cursor.execute.call_args

    assert executed_query is not None

    sql_query, sql_parameters = executed_query.args

    assert "%s" in sql_query
    assert isinstance(sql_parameters, tuple)
    assert len(sql_parameters) == 3
    assert "sql_test_user" not in sql_query
    assert "sqltest@example.com" not in sql_query



def test_registration_rejects_short_password(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "password_test",
            "email": "passwordtest@example.com",
            "password": "Short123!",
            "confirm_password": "Short123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_rejects_mismatched_passwords(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "confirm_test",
            "email": "confirmtest@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "DifferentPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_rejects_username_too_short(client):
    response = client.get("/register")
    html = response.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )
    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "ab",
            "email": "shortname@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_rejects_invalid_username_characters(client):
    response = client.get("/register")
    html = response.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )
    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "test-user!",
            "email": "invalidchars@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_rejects_username_too_long(client):
    response = client.get("/register")
    html = response.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )
    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "a" * 51,
            "email": "longname@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data



def test_registration_rejects_invalid_email(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )
    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "invalid_email",
            "email": "yatus@invalid",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_rejects_email_too_long(client):
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )
    assert match is not None

    long_email = "a" * 244 + "@example.com"

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "long_email",
            "email": long_email,
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert b"Compte cr\xc3\xa9\xc3\xa9 avec succ\xc3\xa8s" not in response.data


def test_registration_handles_duplicate_account(client):
    """
    Vérifie que l'application gère correctement
    une violation de contrainte UNIQUE dans MariaDB.

    Aucun accès réel à MariaDB n'est effectué :
    l'erreur est simulée avec unittest.mock.patch.
    """

    # 1. Ouvrir la page d'inscription pour obtenir un jeton CSRF.
    page = client.get("/register")

    # Récupérer le contenu HTML de la page.
    html = page.get_data(as_text=True)

    # 2. Extraire le jeton CSRF du formulaire.
    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    # Vérifier que le jeton CSRF a bien été trouvé.
    assert match is not None

    csrf_token = match.group(1)

    # 3. Simuler une erreur MariaDB de type IntegrityError.
    # Le code 1062 correspond à une entrée dupliquée.
    with patch(
        "app.routes.get_connection",
        side_effect=pymysql.err.IntegrityError(
            1062,
            "Simulated duplicate entry"
        )
    ):

        # 4. Envoyer une demande d'inscription.
        response = client.post(
            "/register",
            data={
                "csrf_token": csrf_token,
                "username": "duplicate_test",
                "email": "duplicate@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )

    # 5. Vérifier que l'application retourne HTTP 200.
    assert response.status_code == 200

    # 6. Convertir les entités HTML en caractères normaux.
    # Exemple : &#39; devient une apostrophe.
    response_text = unescape(
        response.get_data(as_text=True)
    )

    # 7. Vérifier que le message d'erreur attendu est affiché.
    assert (
        "Ce nom d'utilisateur ou cette adresse e-mail existe déjà."
        in response_text
    )

    # 8. Vérifier que le message technique simulé
    # n'est pas exposé à l'utilisateur.
    assert b"Simulated duplicate entry" not in response.data



def test_registration_rejects_existing_username(client, existing_user):
    """
    Vérifie que MariaDB refuse un username déjà enregistré.

    existing_user crée un compte temporaire et le supprime
    automatiquement après le test.
    """

    # Récupérer un jeton CSRF valide.
    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    # Tenter une inscription avec le username existant.
    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": existing_user["username"],
            "email": "another_username_test@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    # Vérifier le rejet de l'inscription.
    assert response.status_code == 200

    response_text = unescape(
        response.get_data(as_text=True)
    )

    assert "existe déjà" in response_text
    assert b"Duplicate entry" not in response.data

def test_registration_rejects_existing_email(client, existing_user):
    """
    Vérifie que MariaDB refuse une adresse e-mail déjà utilisée.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": f"new_{existing_user['username']}",
            "email": existing_user["email"],
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200

    response_text = unescape(
        response.get_data(as_text=True)
    )

    assert "existe déjà" in response_text
    assert "Duplicate entry" not in response_text

def test_home_page_returns_200(client):
    """
    Vérifie que la page d'accueil est accessible.
    """

    response = client.get("/")

    assert response.status_code == 200
    assert b"<!DOCTYPE html" in response.data

def test_integrity_error_with_failed_rollback(client):
    """
    Vérifie que l'application gère un rollback défaillant
    après une erreur d'intégrité.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    mock_connection = patch(
        "app.routes.get_connection"
    )

    with mock_connection as mocked_get_connection:
        connection = mocked_get_connection.return_value

        connection.cursor.return_value.__enter__.return_value.execute.side_effect = (
            pymysql.err.IntegrityError(
                1062,
                "Simulated duplicate entry"
            )
        )

        connection.rollback.side_effect = pymysql.err.OperationalError(
            2006,
            "Simulated rollback failure"
        )

        response = client.post(
            "/register",
            data={
                "csrf_token": match.group(1),
                "username": "rollback_test",
                "email": "rollback_test@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )

    assert response.status_code == 200
    assert "existe déjà" in unescape(
        response.get_data(as_text=True)
    )

    connection.close.assert_called_once()

def test_database_error_with_failed_rollback(client):
    """
    Vérifie la gestion d'un rollback défaillant
    après une erreur MariaDB.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    with patch("app.routes.get_connection") as mocked_get_connection:
        connection = mocked_get_connection.return_value

        connection.cursor.return_value.__enter__.return_value.execute.side_effect = (
            pymysql.err.OperationalError(
                2003,
                "Simulated database failure"
            )
        )

        connection.rollback.side_effect = pymysql.err.OperationalError(
            2006,
            "Simulated rollback failure"
        )

        response = client.post(
            "/register",
            data={
                "csrf_token": match.group(1),
                "username": "db_rollback_test",
                "email": "db_rollback_test@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )

    assert response.status_code == 503

    response_text = unescape(response.get_data(as_text=True))

    assert "erreur technique" in response_text.lower()
    assert "Simulated rollback failure" not in response_text

    connection.close.assert_called_once()

def test_unexpected_error_with_failed_rollback(client):
    """
    Vérifie la gestion d'un rollback défaillant
    après une exception inattendue.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    with patch("app.routes.get_connection") as mocked_get_connection:
        connection = mocked_get_connection.return_value

        connection.cursor.return_value.__enter__.return_value.execute.side_effect = (
            RuntimeError("Simulated internal failure")
        )

        connection.rollback.side_effect = pymysql.err.OperationalError(
            2006,
            "Simulated rollback failure"
        )

        response = client.post(
            "/register",
            data={
                "csrf_token": match.group(1),
                "username": "internal_rollback_test",
                "email": "internal_rollback@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )

    assert response.status_code == 500

    response_text = unescape(response.get_data(as_text=True))

    assert "erreur interne" in response_text.lower()
    assert "Simulated internal failure" not in response_text
    assert "Simulated rollback failure" not in response_text

    connection.close.assert_called_once()

def test_connection_close_failure(client):
    """
    Vérifie que l'application gère un échec de fermeture
    de la connexion MariaDB sans exposer de détails techniques.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    with patch("app.routes.get_connection") as mocked_get_connection:
        connection = mocked_get_connection.return_value

        connection.close.side_effect = pymysql.err.OperationalError(
            2006,
            "Simulated connection close failure"
        )

        response = client.post(
            "/register",
            data={
                "csrf_token": match.group(1),
                "username": "close_failure_test",
                "email": "close_failure@example.com",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )

    assert response.status_code == 302
    connection.commit.assert_called_once()
    connection.close.assert_called_once()

def test_sql_injection_payload_is_rejected(client):
    """
    Vérifie qu'une entrée contenant une syntaxe SQL
    est rejetée par la validation du formulaire.
    """

    page = client.get("/register")
    html = page.get_data(as_text=True)

    match = re.search(
        r'<input\b(?=[^>]*\bname="csrf_token")'
        r'(?=[^>]*\bvalue="([^"]+)")[^>]*>',
        html
    )

    assert match is not None

    response = client.post(
        "/register",
        data={
            "csrf_token": match.group(1),
            "username": "' OR '1'='1",
            "email": "sqli_test@example.com",
            "password": "StrongPassword123!",
            "confirm_password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert "Ce nom d'utilisateur ou cette adresse e-mail existe déjà." not in unescape(
        response.get_data(as_text=True)
    )
