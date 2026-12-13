from django.conf import settings
from django.shortcuts import redirect
from django.utils.http import urlencode

from .demo import entrar_como_demo
from .models import NIVEL, papel_do_usuario

LIVRES = ("/saude/", "/entrar/", "/demo/", "/static/", "/api/", "/admin/", "/favicon.ico")


class AcessoMiddleware:
    """Exige login em todo o sistema (exceto saúde, login, demo, estáticos e API por token)
    e anexa o papel do usuário à requisição. Na demonstração, o visitante sem sessão entra
    sozinho como o usuário "demo" (operador) e segue para a página pedida."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # "/api/" é a tela de documentação (exige sessão); só os endpoints abaixo dela usam token.
        protegida = request.path == "/api/" or not request.path.startswith(LIVRES)
        # Só em GET/HEAD: login() troca o token CSRF e faria um POST falhar.
        if protegida and not request.user.is_authenticated and settings.DEMO_MODE and request.method in ("GET", "HEAD"):
            entrar_como_demo(request)
        user = request.user
        request.papel = papel_do_usuario(user)
        request.nivel = NIVEL.get(request.papel, 0)
        if not user.is_authenticated and protegida:
            return redirect("/entrar/?" + urlencode({"next": request.get_full_path()}))
        return self.get_response(request)
