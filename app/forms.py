from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    Regexp,
    EqualTo
)


class RegistrationForm(FlaskForm):

    username = StringField(
        "Nom d'utilisateur",
        validators=[
            DataRequired(),
            Length(min=3, max=50),
            Regexp(
                r"^[a-zA-Z0-9_]+$",
                message="Utilise uniquement lettres, chiffres et underscore."
            )
        ]
    )

    email = StringField(
        "Adresse e-mail",
        validators=[
            DataRequired(),
            Email(),
            Length(max=255)
        ]
    )

    password = PasswordField(
        "Mot de passe",
        validators=[
            DataRequired(),
            Length(min=12, max=128)
        ]
    )

    confirm_password = PasswordField(
        "Confirmer le mot de passe",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Les mots de passe ne correspondent pas."
            )
        ]
    )

    submit = SubmitField("Créer mon compte")
