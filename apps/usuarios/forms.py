from django.contrib.auth.forms import AuthenticationForm


class EmailAuthenticationForm(AuthenticationForm):
    username = AuthenticationForm.base_fields["username"]
    username.label = "Email"
    username.widget.attrs.update({
        "class": "form-control",
        "placeholder": "correo@institucion.edu",
        "autofocus": True,
    })

    password = AuthenticationForm.base_fields["password"]
    password.label = "Contrasena"
    password.widget.attrs.update({
        "class": "form-control",
        "placeholder": "Contrasena",
    })
