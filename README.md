# WEBSEC LAB

**A Flask-based web security laboratory for learning, implementing, and testing web application security controls.**

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-black?logo=flask)](https://flask.palletsprojects.com/)
[![MariaDB](https://img.shields.io/badge/Database-MariaDB-003545?logo=mariadb)](https://mariadb.org/)
[![Tests](https://img.shields.io/badge/Tests-23%20passing-success)](https://pytest.org/)

## Overview

WEBSEC LAB is an educational web application security project built with Flask and MariaDB.

Its purpose is to provide a controlled environment for understanding common web application security risks and implementing defensive programming practices.

The current version focuses on securing a user registration workflow through input validation, password hashing, CSRF protection, parameterized SQL queries, security headers, and controlled error handling.

## Security Features

| Security control | Implementation |
|---|---|
| CSRF protection | Flask-WTF CSRFProtect |
| SQL injection prevention | Parameterized SQL queries |
| Password security | Werkzeug Scrypt password hashing |
| Input validation | WTForms validators |
| XSS mitigation | Jinja2 automatic template escaping |
| Security headers | CSP, X-Frame-Options, X-Content-Type-Options |
| Session cookie protection | HttpOnly and SameSite=Lax |
| Error handling | Generic responses without exposing internal details |
| Database security | Dedicated application database account |
| Dependency auditing | pip-audit |

## Technology Stack

- **Backend:** Python, Flask
- **Database:** MariaDB
- **Database driver:** PyMySQL
- **Forms and validation:** Flask-WTF, WTForms
- **Templates:** Jinja2
- **Password hashing:** Werkzeug
- **Testing:** Pytest
- **Configuration:** python-dotenv

## Project Structure

```text
websec-lab/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── forms.py
│   ├── routes.py
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   └── templates/
│       ├── csrf_error.html
│       ├── index.html
│       └── register.html
├── tests/
│   ├── conftest.py
│   ├── test_registration.py
│   └── test_security_headers.py
├── .env.example
├── .gitignore
├── config.py
├── requirements.txt
└── run.py
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/thiamyatma/websec-lab.git
cd websec-lab
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure MariaDB

Create a dedicated database named `websec_lab` and an application database account.

The application expects a `users` table with the following columns:

- `id`: primary key
- `username`: unique username
- `email`: unique email address
- `password_hash`: password hash

The application account should have only the privileges required by the application.

### 5. Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
nano .env
```

Configure the following variables with your own local values:

```dotenv
SECRET_KEY=your-long-random-secret
DB_HOST=localhost
DB_PORT=3306
DB_NAME=websec_lab
DB_USER=websec_user
DB_PASSWORD=your-database-password
```

**Never commit `.env` or publish real credentials.**

### 6. Start the application

```bash
python run.py
```

Open the local application in your browser at:

```text
http://127.0.0.1:5000
```

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Audit Python dependencies:

```bash
python -m pip_audit
```

Check dependency consistency:

```bash
python -m pip check
```

### Current test results

The project has reached **23 passing automated tests** in its current test suite.

The tests cover registration behavior, validation, CSRF handling, database errors, SQL parameterization, security headers, and selected SQL injection input cases.

## Security Scope

WEBSEC LAB is an educational project running in a controlled environment.

The current implementation demonstrates defensive security controls. It is not a complete production-ready application or a comprehensive vulnerability scanner.

The local development configuration uses HTTP. Production deployment should use HTTPS, enable secure session cookies, configure HSTS, and apply appropriate server-side hardening.

## Roadmap

- [x] Flask application architecture
- [x] MariaDB integration
- [x] Secure registration workflow
- [x] CSRF protection
- [x] Parameterized SQL queries
- [x] Password hashing
- [x] Security headers
- [x] Automated tests
- [x] Dependency security audit
- [ ] Add application screenshots
- [ ] Expand security test coverage
- [ ] Add authentication and session management
- [ ] Add further security testing scenarios
- [ ] Document deployment hardening

## Author

**Ibrahima Yatma Thiam**

Computer Science Student | Cybersecurity Enthusiast

GitHub: [@thiamyatma](https://github.com/thiamyatma)

Project repository: [WEBSEC LAB](https://github.com/thiamyatma/websec-lab)

---

*Built for hands-on learning, secure development practices, and web application security research.*

## Application Screenshots

### Home Page
![WEBSEC LAB Home Page](docs/screenshots/home.png)

### Registration Form
![User Registration Form](docs/screenshots/registration.png)

### Automated Tests
![Pytest Results](docs/screenshots/tests.png)
