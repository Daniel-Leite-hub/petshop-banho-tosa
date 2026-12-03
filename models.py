from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional


class Porte(Enum):
    PEQUENO = "Pequeno"
    MEDIO = "Médio"
    GRANDE = "Grande"

    @classmethod
    def from_value(cls, valor: str) -> "Porte":
        for porte in cls:
            if porte.value == valor:
                return porte
        raise ValueError(f"Porte inválido: {valor}")


class TipoServico(Enum):
    BANHO = "Banho"
    TOSA = "Tosa"
    HIDRATACAO = "Hidratação"
    PACOTE_COMPLETO = "Pacote Completo"

    @classmethod
    def from_value(cls, valor: str) -> "TipoServico":
        for tipo in cls:
            if tipo.value == valor:
                return tipo
        raise ValueError(f"Serviço inválido: {valor}")


class Atendente:
    """Representa o funcionário autorizado a operar o sistema."""

    def __init__(self, nome: str, usuario: str, senha: str) -> None:
        self.nome = nome.strip()
        self.usuario = usuario.strip()
        self.__senha = senha

    def autenticar(self, usuario: str, senha: str) -> bool:
        return self.usuario == usuario.strip() and self.__senha == senha


class Animal:
    """Representa um animal cadastrado para o atendimento."""

    def __init__(self, nome: str, porte: Porte) -> None:
        nome_limpo = nome.strip()
        if not nome_limpo:
            raise ValueError("Informe o nome do animal.")
        self.nome = nome_limpo
        self.porte = porte

    def chave(self) -> tuple:
        return (self.nome.lower(), self.porte)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Animal):
            return NotImplemented
        return self.chave() == other.chave()

    def __hash__(self) -> int:
        return hash(self.chave())


class Tutor:
    """Representa o responsável pelos animais atendidos."""

    def __init__(self, nome: str, telefone: str) -> None:
        nome_limpo = nome.strip()
        telefone_limpo = telefone.strip()
        if not nome_limpo:
            raise ValueError("Informe o nome do tutor.")
        digitos = [c for c in telefone_limpo if c.isdigit()]
        if len(digitos) < 8:
            raise ValueError("Informe um telefone válido (mínimo de 8 dígitos).")

        self.nome = nome_limpo
        self.telefone = telefone_limpo
        self.animais: List[Animal] = []

    def adicionar_animal(self, animal: Animal) -> None:
        if animal not in self.animais:
            self.animais.append(animal)


class Servico:
    """Define o tipo de serviço, tabela de preços por porte e duração estimada."""

    TABELA_PRECOS = {
        TipoServico.BANHO: {
            Porte.PEQUENO: 45.00,
            Porte.MEDIO: 60.00,
            Porte.GRANDE: 80.00,
        },
        TipoServico.TOSA: {
            Porte.PEQUENO: 50.00,
            Porte.MEDIO: 65.00,
            Porte.GRANDE: 85.00,
        },
        TipoServico.HIDRATACAO: {
            Porte.PEQUENO: 35.00,
            Porte.MEDIO: 45.00,
            Porte.GRANDE: 60.00,
        },
        TipoServico.PACOTE_COMPLETO: {
            Porte.PEQUENO: 110.00,
            Porte.MEDIO: 145.00,
            Porte.GRANDE: 190.00,
        },
    }

    TABELA_DURACAO_MINUTOS = {
        TipoServico.BANHO: {
            Porte.PEQUENO: 40,
            Porte.MEDIO: 55,
            Porte.GRANDE: 70,
        },
        TipoServico.TOSA: {
            Porte.PEQUENO: 45,
            Porte.MEDIO: 60,
            Porte.GRANDE: 75,
        },
        TipoServico.HIDRATACAO: {
            Porte.PEQUENO: 25,
            Porte.MEDIO: 35,
            Porte.GRANDE: 45,
        },
        TipoServico.PACOTE_COMPLETO: {
            Porte.PEQUENO: 90,
            Porte.MEDIO: 120,
            Porte.GRANDE: 150,
        },
    }

    def __init__(self, tipo: TipoServico) -> None:
        self.tipo = tipo

    def calcular_preco(self, porte: Porte) -> float:
        return self.TABELA_PRECOS[self.tipo][porte]

    def calcular_duracao_minutos(self, porte: Porte) -> int:
        return self.TABELA_DURACAO_MINUTOS[self.tipo][porte]


class ItemAtendimento:
    """Associa um animal a um serviço solicitado dentro de um atendimento."""

    def __init__(self, animal: Animal, servico: Servico) -> None:
        self.animal = animal
        self.servico = servico
        self.preco = servico.calcular_preco(animal.porte)
        self.duracao_minutos = servico.calcular_duracao_minutos(animal.porte)


class Atendimento:
    """Agrupa o tutor, o atendente e os serviços solicitados para os animais."""

    TEMPO_PREPARO_MINUTOS = 15

    def __init__(
        self,
        codigo: int,
        tutor: Tutor,
        atendente: Atendente,
        data_hora_entrada: Optional[datetime] = None,
    ) -> None:
        self.codigo = codigo
        self.tutor = tutor
        self.atendente = atendente
        self.data_hora_entrada = data_hora_entrada or datetime.now()
        self.itens: List[ItemAtendimento] = []

    def adicionar_item(self, animal: Animal, servico: Servico) -> ItemAtendimento:
        for existente in self.itens:
            if existente.animal == animal and existente.servico.tipo == servico.tipo:
                raise ValueError(
                    f"O animal '{animal.nome}' já possui o serviço '{servico.tipo.value}' adicionado."
                )
        self.tutor.adicionar_animal(animal)
        item = ItemAtendimento(animal, servico)
        self.itens.append(item)
        return item

    def remover_item(self, indice: int) -> None:
        if 0 <= indice < len(self.itens):
            removido = self.itens.pop(indice)
            if not any(item.animal == removido.animal for item in self.itens):
                if removido.animal in self.tutor.animais:
                    self.tutor.animais.remove(removido.animal)

    def quantidade_animais_distintos(self) -> int:
        return len({item.animal for item in self.itens})

    def calcular_subtotal(self) -> float:
        return round(sum(item.preco for item in self.itens), 2)

    def calcular_percentual_desconto(self) -> float:
        """
        Método extra 1: Desconto progressivo conforme a quantidade de animais distintos.
        - 1 animal: 0%
        - 2 animais: 5%
        - 3 animais: 10%
        - 4 ou mais animais: 15%
        """
        qtd_animais = self.quantidade_animais_distintos()
        if qtd_animais >= 4:
            return 0.15
        if qtd_animais == 3:
            return 0.10
        if qtd_animais == 2:
            return 0.05
        return 0.0

    def calcular_desconto(self) -> float:
        return round(self.calcular_subtotal() * self.calcular_percentual_desconto(), 2)

    def calcular_total(self) -> float:
        return round(self.calcular_subtotal() - self.calcular_desconto(), 2)

    def calcular_tempo_total_minutos(self) -> int:
        if not self.itens:
            return 0
        return sum(item.duracao_minutos for item in self.itens) + self.TEMPO_PREPARO_MINUTOS

    def calcular_horario_retirada(self) -> Optional[datetime]:
        """
        Método extra 2: Calcula o horário previsto de retirada somando a duração
        estimada de cada serviço (por porte) + 15 min de preparo ao horário de entrada.
        """
        minutos = self.calcular_tempo_total_minutos()
        if minutos == 0:
            return None
        return self.data_hora_entrada + timedelta(minutes=minutos)

    def to_dict(self) -> dict:
        retirada = self.calcular_horario_retirada()
        return {
            "codigo": self.codigo,
            "tutor": self.tutor.nome,
            "telefone": self.tutor.telefone,
            "atendente": self.atendente.nome,
            "data_hora_entrada": self.data_hora_entrada.strftime("%d/%m/%Y %H:%M"),
            "horario_retirada": retirada.strftime("%d/%m/%Y %H:%M") if retirada else "-",
            "subtotal": self.calcular_subtotal(),
            "percentual_desconto": int(self.calcular_percentual_desconto() * 100),
            "desconto": self.calcular_desconto(),
            "total": self.calcular_total(),
            "itens": [
                {
                    "animal": item.animal.nome,
                    "porte": item.animal.porte.value,
                    "servico": item.servico.tipo.value,
                    "preco": item.preco,
                }
                for item in self.itens
            ],
        }

    @classmethod
    def from_dict(cls, dados: dict, atendente: Atendente) -> "Atendimento":
        tutor = Tutor(dados["tutor"], dados["telefone"])
        entrada = datetime.strptime(dados["data_hora_entrada"], "%d/%m/%Y %H:%M")
        atendimento = cls(int(dados["codigo"]), tutor, atendente, data_hora_entrada=entrada)
        for item_dict in dados.get("itens", []):
            animal = Animal(item_dict["animal"], Porte.from_value(item_dict["porte"]))
            servico = Servico(TipoServico.from_value(item_dict["servico"]))
            atendimento.adicionar_item(animal, servico)
        return atendimento
