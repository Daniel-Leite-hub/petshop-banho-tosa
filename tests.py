import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

from models import Animal, Porte, Servico, TipoServico
from sistema import SistemaPetShop


class TestSistemaPetShop(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.caminho_json = Path(self.temp_dir.name) / "atendimentos.json"
        self.sistema = SistemaPetShop(caminho_dados=self.caminho_json)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_autenticacao_valida_e_invalida(self) -> None:
        self.assertIsNone(self.sistema.autenticar("admin", "errada"))
        atendente = self.sistema.autenticar("admin", "1234")
        self.assertIsNotNone(atendente)
        self.assertEqual(atendente.nome, "Daniel Alves")

    def test_preco_por_porte(self) -> None:
        banho = Servico(TipoServico.BANHO)
        self.assertEqual(banho.calcular_preco(Porte.PEQUENO), 45.00)
        self.assertEqual(banho.calcular_preco(Porte.MEDIO), 60.00)
        self.assertEqual(banho.calcular_preco(Porte.GRANDE), 80.00)

    def test_validacao_tutor_e_servicos_duplicados(self) -> None:
        self.sistema.autenticar("admin", "1234")
        with self.assertRaises(ValueError):
            self.sistema.criar_atendimento("", "(86) 99999-1234")
        with self.assertRaises(ValueError):
            self.sistema.criar_atendimento("João", "123")

        atend = self.sistema.criar_atendimento("João Silva", "(86) 98888-1111")
        atend.adicionar_item(Animal("Thor", Porte.GRANDE), Servico(TipoServico.BANHO))
        # Mesmo animal com serviço diferente é permitido e continua contando 1 animal distinto
        atend.adicionar_item(Animal("thor", Porte.GRANDE), Servico(TipoServico.TOSA))
        self.assertEqual(atend.quantidade_animais_distintos(), 1)
        self.assertEqual(len(atend.tutor.animais), 1)
        self.assertEqual(atend.calcular_percentual_desconto(), 0.0)

        # Mesmo animal + mesmo serviço deve ser bloqueado
        with self.assertRaises(ValueError):
            atend.adicionar_item(Animal("Thor", Porte.GRANDE), Servico(TipoServico.BANHO))

    def test_desconto_progressivo_e_horario_retirada(self) -> None:
        self.sistema.autenticar("admin", "1234")
        atend = self.sistema.criar_atendimento("Maria Clara", "(86) 99999-1234")
        atend.data_hora_entrada = datetime(2026, 12, 3, 14, 0)

        # 1 animal: 0%
        atend.adicionar_item(Animal("Thor", Porte.GRANDE), Servico(TipoServico.BANHO))
        self.assertEqual(atend.calcular_percentual_desconto(), 0.0)
        self.assertEqual(atend.calcular_total(), 80.00)

        # 2 animais: 5%
        atend.adicionar_item(Animal("Mel", Porte.PEQUENO), Servico(TipoServico.TOSA))
        self.assertEqual(atend.calcular_percentual_desconto(), 0.05)
        self.assertEqual(atend.calcular_subtotal(), 130.00)
        self.assertEqual(atend.calcular_desconto(), 6.50)
        self.assertEqual(atend.calcular_total(), 123.50)

        # Tempo: 70 (banho G) + 45 (tosa P) + 15 (preparo) = 130 min -> 16:10
        retirada = atend.calcular_horario_retirada()
        self.assertIsNotNone(retirada)
        self.assertEqual(retirada.strftime("%H:%M"), "16:10")

        # 3 animais: 10%
        atend.adicionar_item(Animal("Bob", Porte.MEDIO), Servico(TipoServico.HIDRATACAO))
        self.assertEqual(atend.calcular_percentual_desconto(), 0.10)
        self.assertEqual(atend.calcular_subtotal(), 175.00)
        self.assertEqual(atend.calcular_desconto(), 17.50)
        self.assertEqual(atend.calcular_total(), 157.50)

        # 4 animais: 15% (teto máximo)
        atend.adicionar_item(Animal("Nina", Porte.PEQUENO), Servico(TipoServico.BANHO))
        self.assertEqual(atend.calcular_percentual_desconto(), 0.15)
        self.assertEqual(atend.calcular_subtotal(), 220.00)
        self.assertEqual(atend.calcular_desconto(), 33.00)
        self.assertEqual(atend.calcular_total(), 187.00)

        # Remover último animal volta para 3 animais (10%)
        atend.remover_item(3)
        self.assertEqual(atend.quantidade_animais_distintos(), 3)
        self.assertEqual(len(atend.tutor.animais), 3)
        self.assertEqual(atend.calcular_percentual_desconto(), 0.10)

    def test_persistencia_e_recarregamento_entre_sessoes(self) -> None:
        self.sistema.autenticar("admin", "1234")
        atend1 = self.sistema.criar_atendimento("Carlos Eduardo", "(86) 99123-4567")
        atend1.data_hora_entrada = datetime(2026, 12, 3, 9, 30)
        atend1.adicionar_item(Animal("Rex", Porte.MEDIO), Servico(TipoServico.PACOTE_COMPLETO))
        self.sistema.registrar_atendimento(atend1)

        # Nova instância simula reabrir o aplicativo
        sistema_reaberto = SistemaPetShop(caminho_dados=self.caminho_json)
        historico = sistema_reaberto.listar_atendimentos()
        self.assertEqual(len(historico), 1)
        self.assertEqual(historico[0].codigo, 1)
        self.assertEqual(historico[0].tutor.nome, "Carlos Eduardo")
        self.assertEqual(historico[0].calcular_total(), 145.00)

        # Próximo atendimento deve continuar do código 2
        sistema_reaberto.autenticar("atendente", "pet123")
        atend2 = sistema_reaberto.criar_atendimento("Ana Beatriz", "(86) 99456-7890")
        atend2.adicionar_item(Animal("Belinha", Porte.PEQUENO), Servico(TipoServico.BANHO))
        reg2 = sistema_reaberto.registrar_atendimento(atend2)
        self.assertEqual(reg2.codigo, 2)

    def test_relatorio_faturamento_e_estatisticas_do_dia(self) -> None:
        self.sistema.autenticar("admin", "1234")

        # Dia anterior (não deve entrar no filtro do dia 03/12/2026)
        ant = self.sistema.criar_atendimento("Pedro", "(86) 99000-0001")
        ant.data_hora_entrada = datetime(2026, 12, 2, 10, 0)
        ant.adicionar_item(Animal("Toby", Porte.PEQUENO), Servico(TipoServico.BANHO))
        self.sistema.registrar_atendimento(ant)

        # Dia 03/12/2026 - Atendimento 1 (1 animal, sem desconto = R$ 145,00)
        a1 = self.sistema.criar_atendimento("Carlos Eduardo", "(86) 99123-4567")
        a1.data_hora_entrada = datetime(2026, 12, 3, 9, 30)
        a1.adicionar_item(Animal("Rex", Porte.MEDIO), Servico(TipoServico.PACOTE_COMPLETO))
        self.sistema.registrar_atendimento(a1)

        # Dia 03/12/2026 - Atendimento 2 (2 animais, 5% desc: 130 - 6.50 = 123.50)
        a2 = self.sistema.criar_atendimento("Maria Clara", "(86) 99945-2108")
        a2.data_hora_entrada = datetime(2026, 12, 3, 14, 0)
        a2.adicionar_item(Animal("Thor", Porte.GRANDE), Servico(TipoServico.BANHO))
        a2.adicionar_item(Animal("Mel", Porte.PEQUENO), Servico(TipoServico.TOSA))
        self.sistema.registrar_atendimento(a2)

        # Dia 03/12/2026 - Atendimento 3 (1 animal, Banho Médio = 60.00)
        a3 = self.sistema.criar_atendimento("Lucas Mendes", "(86) 99876-5432")
        a3.data_hora_entrada = datetime(2026, 12, 3, 15, 30)
        a3.adicionar_item(Animal("Pipoca", Porte.MEDIO), Servico(TipoServico.BANHO))
        self.sistema.registrar_atendimento(a3)

        rel_dia = self.sistema.gerar_relatorio_diario(data_referencia=date(2026, 12, 3))
        self.assertEqual(rel_dia["periodo"], "03/12/2026")
        self.assertEqual(rel_dia["total_atendimentos"], 3)
        self.assertEqual(rel_dia["total_animais"], 4)
        self.assertEqual(rel_dia["total_servicos"], 4)
        self.assertEqual(rel_dia["faturamento_bruto"], 335.00)
        self.assertEqual(rel_dia["total_descontos"], 6.50)
        self.assertEqual(rel_dia["faturamento_liquido"], 328.50)
        self.assertEqual(rel_dia["ticket_medio"], 109.50)
        self.assertEqual(rel_dia["servico_mais_procurado"], "Banho (2x)")
        self.assertEqual(rel_dia["contagem_portes"]["Médio"], 2)
        self.assertEqual(rel_dia["contagem_portes"]["Grande"], 1)
        self.assertEqual(rel_dia["contagem_portes"]["Pequeno"], 1)

        # Modo geral inclui o atendimento do dia anterior
        rel_geral = self.sistema.gerar_relatorio_diario(apenas_data=False)
        self.assertEqual(rel_geral["total_atendimentos"], 4)
        self.assertEqual(rel_geral["faturamento_liquido"], 373.50)

        # Dia sem registros retorna tudo zerado
        rel_vazio = self.sistema.gerar_relatorio_diario(data_referencia=date(2026, 12, 10))
        self.assertEqual(rel_vazio["total_atendimentos"], 0)
        self.assertEqual(rel_vazio["ticket_medio"], 0.0)
        self.assertEqual(rel_vazio["servico_mais_procurado"], "-")


if __name__ == "__main__":
    unittest.main()
