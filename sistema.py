import json
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from models import Animal, Atendente, Atendimento, Porte, Servico, TipoServico, Tutor


class SistemaPetShop:
    """Controlador principal do sistema de banho e tosa."""

    def __init__(self, caminho_dados: Optional[Path] = None) -> None:
        self.atendentes: List[Atendente] = [
            Atendente("Daniel Alves", "admin", "1234"),
            Atendente("Atendente Padrão", "atendente", "pet123"),
        ]
        self.atendente_logado: Optional[Atendente] = None
        self.atendimentos: List[Atendimento] = []
        self._proximo_codigo = 1
        self.caminho_dados = caminho_dados or (Path(__file__).parent / "atendimentos.json")
        self._carregar_de_arquivo()

    def autenticar(self, usuario: str, senha: str) -> Optional[Atendente]:
        usuario = usuario.strip()
        for atendente in self.atendentes:
            if atendente.autenticar(usuario, senha):
                self.atendente_logado = atendente
                return atendente
        return None

    def encerrar_sessao(self) -> None:
        self.atendente_logado = None

    def consultar_preco(self, tipo_servico: TipoServico, porte: Porte) -> float:
        return Servico(tipo_servico).calcular_preco(porte)

    def simular_resumo(self, itens: List[Tuple[Animal, Servico]]) -> Optional[Atendimento]:
        """Monta um atendimento temporário para calcular prévia de desconto, total e retirada."""
        if not self.atendente_logado or not itens:
            return None
        atendimento = Atendimento(0, Tutor("Simulação", "00000000"), self.atendente_logado)
        for animal, servico in itens:
            atendimento.adicionar_item(animal, servico)
        return atendimento

    def criar_atendimento(self, nome_tutor: str, telefone: str) -> Atendimento:
        if not self.atendente_logado:
            raise PermissionError("É necessário realizar login antes de registrar atendimentos.")
        tutor = Tutor(nome_tutor, telefone)
        return Atendimento(self._proximo_codigo, tutor, self.atendente_logado)

    def registrar_atendimento(self, atendimento: Atendimento) -> Atendimento:
        if not atendimento.itens:
            raise ValueError("Adicione pelo menos um animal e serviço antes de registrar.")

        # Executa os cálculos finais antes de persistir o atendimento
        atendimento.calcular_desconto()
        atendimento.calcular_total()
        atendimento.calcular_horario_retirada()

        atendimento.codigo = self._proximo_codigo
        self._proximo_codigo += 1
        self.atendimentos.append(atendimento)
        self._salvar_em_arquivo()
        return atendimento

    def listar_atendimentos(self) -> List[Atendimento]:
        return list(self.atendimentos)

    def gerar_relatorio_diario(
        self,
        data_referencia: Optional[date] = None,
        apenas_data: bool = True,
    ) -> dict:
        """
        Gera o relatório de faturamento e estatísticas operacionais do dia
        (ou de todo o histórico quando apenas_data=False).
        """
        alvo = data_referencia or date.today()
        if apenas_data:
            filtrados = [
                a for a in self.atendimentos if a.data_hora_entrada.date() == alvo
            ]
            periodo_label = alvo.strftime("%d/%m/%Y")
        else:
            filtrados = list(self.atendimentos)
            periodo_label = "Todos os registros"

        contagem_servicos: Dict[str, int] = {s.value: 0 for s in TipoServico}
        faturamento_servicos: Dict[str, float] = {s.value: 0.0 for s in TipoServico}
        contagem_portes: Dict[str, int] = {p.value: 0 for p in Porte}
        contador_servicos: Counter = Counter()

        faturamento_bruto = 0.0
        total_descontos = 0.0
        faturamento_liquido = 0.0
        total_animais = 0
        total_servicos = 0

        for atend in filtrados:
            faturamento_bruto += atend.calcular_subtotal()
            total_descontos += atend.calcular_desconto()
            faturamento_liquido += atend.calcular_total()
            total_animais += atend.quantidade_animais_distintos()
            for item in atend.itens:
                nome_servico = item.servico.tipo.value
                nome_porte = item.animal.porte.value
                contagem_servicos[nome_servico] += 1
                faturamento_servicos[nome_servico] = round(
                    faturamento_servicos[nome_servico] + item.preco, 2
                )
                contagem_portes[nome_porte] += 1
                contador_servicos[nome_servico] += 1
                total_servicos += 1

        total_atendimentos = len(filtrados)
        ticket_medio = (
            round(faturamento_liquido / total_atendimentos, 2)
            if total_atendimentos > 0
            else 0.0
        )

        if contador_servicos:
            top_nome, top_qtd = contador_servicos.most_common(1)[0]
            servico_mais_procurado = f"{top_nome} ({top_qtd}x)"
        else:
            servico_mais_procurado = "-"

        return {
            "periodo": periodo_label,
            "total_atendimentos": total_atendimentos,
            "total_animais": total_animais,
            "total_servicos": total_servicos,
            "faturamento_bruto": round(faturamento_bruto, 2),
            "total_descontos": round(total_descontos, 2),
            "faturamento_liquido": round(faturamento_liquido, 2),
            "ticket_medio": ticket_medio,
            "servico_mais_procurado": servico_mais_procurado,
            "contagem_servicos": contagem_servicos,
            "faturamento_servicos": faturamento_servicos,
            "contagem_portes": contagem_portes,
        }

    def _buscar_atendente_por_nome(self, nome: str) -> Atendente:
        for atendente in self.atendentes:
            if atendente.nome == nome:
                return atendente
        return Atendente(nome, "historico", "")

    def _salvar_em_arquivo(self) -> None:
        dados = [a.to_dict() for a in self.atendimentos]
        self.caminho_dados.write_text(
            json.dumps(dados, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _carregar_de_arquivo(self) -> None:
        if not self.caminho_dados.exists():
            return
        try:
            bruto = json.loads(self.caminho_dados.read_text(encoding="utf-8"))
            if not isinstance(bruto, list):
                return
            for registro in bruto:
                atendente = self._buscar_atendente_por_nome(registro.get("atendente", "Atendente"))
                atendimento = Atendimento.from_dict(registro, atendente)
                self.atendimentos.append(atendimento)
            if self.atendimentos:
                self._proximo_codigo = max(a.codigo for a in self.atendimentos) + 1
        except (ValueError, KeyError, json.JSONDecodeError):
            self.atendimentos = []
            self._proximo_codigo = 1
