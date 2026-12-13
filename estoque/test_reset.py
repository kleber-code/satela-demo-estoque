from datetime import datetime, timedelta

from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from estoque.models import Categoria, Produto
from estoque.management.commands.reset_diario import FUSO, proxima_execucao


class ResetDiarioTests(TestCase):
    @override_settings(DEMO_MODE=True)
    def test_reset_apaga_mudancas_do_visitante_e_sessoes_vencidas(self):
        call_command("reset_diario", verbosity=0, stdout=open("/dev/null", "w"))  # parte de um banco vazio
        total = Produto.objects.count()
        self.assertGreater(total, 0)
        Categoria.objects.create(nome="Do visitante")
        Session.objects.create(session_key="vencida", session_data="x", expire_date=timezone.now() - timedelta(seconds=1))
        Session.objects.create(session_key="valida", session_data="x", expire_date=timezone.now() + timedelta(hours=1))

        call_command("reset_diario", stdout=open("/dev/null", "w"))

        self.assertEqual(Produto.objects.count(), total)
        self.assertFalse(Categoria.objects.filter(nome="Do visitante").exists())
        self.assertEqual(list(Session.objects.values_list("session_key", flat=True)), ["valida"])
        with override_settings(DEMO_MODE=False):  # fora da demonstração nada é apagado
            Categoria.objects.create(nome="Do visitante")
            antes = Produto.objects.count()
            call_command("reset_diario", stdout=open("/dev/null", "w"))
            self.assertEqual(Produto.objects.count(), antes)

    def test_proxima_execucao_as_4h_de_sao_paulo(self):
        antes = datetime(2026, 12, 13, 3, 59, tzinfo=FUSO)
        self.assertEqual(proxima_execucao(antes), datetime(2026, 12, 13, 4, 0, tzinfo=FUSO))
        na_hora = datetime(2026, 12, 13, 4, 0, tzinfo=FUSO)
        self.assertEqual(proxima_execucao(na_hora), datetime(2026, 12, 14, 4, 0, tzinfo=FUSO))
