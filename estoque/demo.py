"""Entrada nas contas de demonstração (sem senha, sem acesso ao /admin/)."""
from django.contrib.auth import login
from django.contrib.auth.models import User

from .models import Papel, Perfil


def entrar_como_demo(request, leitura=False):
    username, papel = ("demo.leitura", Papel.LEITURA) if leitura else ("demo", Papel.OPERADOR)
    user, criado = User.objects.get_or_create(
        username=username, defaults={"first_name": "Visitante", "last_name": "(leitura)" if leitura else "(demo)"}
    )
    if criado or user.has_usable_password():
        user.set_unusable_password()
        user.save()
    Perfil.objects.update_or_create(user=user, defaults={"papel": papel})
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
