from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import List, Optional, Protocol


# ============================================================
# EXCEÇÕES DE DOMÍNIO
# ============================================================

class BancoErro(Exception):
    """Exceção base para erros do domínio bancário."""


class ClienteJaExisteError(BancoErro):
    """Lançada quando já existe cliente com o mesmo CPF."""


class ClienteNaoEncontradoError(BancoErro):
    """Lançada quando o cliente não é encontrado."""


class ContaNaoEncontradaError(BancoErro):
    """Lançada quando a conta não é encontrada."""


class ValorInvalidoError(BancoErro):
    """Lançada quando um valor monetário é inválido."""


class SaldoInsuficienteError(BancoErro):
    """Lançada quando não há saldo suficiente para a operação."""


class LimiteExcedidoError(BancoErro):
    """Lançada quando o valor do saque excede o limite da conta."""


class LimiteSaquesExcedidoError(BancoErro):
    """Lançada quando a quantidade máxima de saques foi atingida."""


# ============================================================
# INTERFACES (EM PYTHON, VIA PROTOCOL)
# ============================================================

class Registravel(Protocol):
    """
    Interface para objetos que podem ser executados/registrados em uma conta.

    Qualquer classe que implemente 'executar(conta)' atende ao contrato.
    """
    def executar(self, conta: "Conta") -> None:
        ...


# ============================================================
# OBJETOS DE VALOR / APOIO
# ============================================================

@dataclass(frozen=True)
class Endereco:
    """
    Representa o endereço do cliente.
    """
    logradouro: str
    numero: str
    bairro: str
    cidade: str
    estado: str

    def __str__(self) -> str:
        return f"{self.logradouro}, {self.numero} - {self.bairro} - {self.cidade}/{self.estado}"


@dataclass(frozen=True)
class Lancamento:
    """
    Representa um registro histórico de movimentação bancária.
    """
    data_hora: datetime
    descricao: str
    valor: Decimal


# ============================================================
# CLASSES DE HISTÓRICO
# ============================================================

class Historico:
    """
    Mantém o histórico de movimentações de uma conta.

    Encapsulamento:
    - A lista interna não deve ser alterada diretamente por código externo.
    """
    def __init__(self) -> None:
        self._lancamentos: List[Lancamento] = []

    @property
    def lancamentos(self) -> List[Lancamento]:
        """
        Retorna uma cópia da lista para proteger o estado interno.
        """
        return list(self._lancamentos)

    def adicionar(self, descricao: str, valor: Decimal) -> None:
        """
        Adiciona um lançamento ao histórico.
        """
        self._lancamentos.append(
            Lancamento(
                data_hora=datetime.now(),
                descricao=descricao,
                valor=valor,
            )
        )

    def contar_saques(self) -> int:
        """
        Conta quantos saques foram realizados.
        """
        return sum(1 for item in self._lancamentos if item.descricao == "Saque")


# ============================================================
# CLASSES DE CLIENTE
# ============================================================

class Cliente(ABC):
    """
    Classe abstrata para clientes.

    Herança:
    - PessoaFisica especializa Cliente.
    """
    def __init__(self, codigo: int, endereco: Endereco) -> None:
        self._codigo = codigo
        self._endereco = endereco
        self._contas: List[Conta] = []

    @property
    def codigo(self) -> int:
        return self._codigo

    @property
    def endereco(self) -> Endereco:
        return self._endereco

    @property
    def contas(self) -> List["Conta"]:
        """
        Retorna cópia da lista de contas para preservar encapsulamento.
        """
        return list(self._contas)

    def vincular_conta(self, conta: "Conta") -> None:
        """
        Associa uma conta ao cliente.
        """
        self._contas.append(conta)

    def realizar_operacao(self, conta: "Conta", operacao: Registravel) -> None:
        """
        Executa uma operação financeira em uma conta do cliente.
        """
        if conta not in self._contas:
            raise ContaNaoEncontradaError("A conta informada não pertence a este cliente.")

        operacao.executar(conta)

    @abstractmethod
    def identificador(self) -> str:
        """
        Retorna um identificador textual do cliente.
        """
        raise NotImplementedError


class PessoaFisica(Cliente):
    """
    Representa um cliente pessoa física.

    Herança:
    - PessoaFisica herda de Cliente.
    """
    def __init__(
        self,
        codigo: int,
        nome: str,
        cpf: str,
        data_nascimento: str,
        endereco: Endereco,
    ) -> None:
        super().__init__(codigo=codigo, endereco=endereco)
        self._nome = nome
        self._cpf = cpf
        self._data_nascimento = data_nascimento

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def cpf(self) -> str:
        return self._cpf

    @property
    def data_nascimento(self) -> str:
        return self._data_nascimento

    def identificador(self) -> str:
        return f"{self._nome} | CPF: {self._cpf}"

    def __str__(self) -> str:
        return f"{self.identificador()} | Endereço: {self.endereco}"


# ============================================================
# CLASSES DE CONTA
# ============================================================

class Conta(ABC):
    """
    Classe abstrata para contas bancárias.

    Conceitos aplicados:
    - Encapsulamento: atributos protegidos por propriedades.
    - Abstração: classe base define o contrato comum.
    - Polimorfismo: subclasses podem redefinir comportamentos.
    """
    AGENCIA_PADRAO = "0001"

    def __init__(self, numero: int, titular: Cliente) -> None:
        self._numero = numero
        self._titular = titular
        self._saldo = Decimal("0.00")
        self._historico = Historico()

    @property
    def numero(self) -> int:
        return self._numero

    @property
    def agencia(self) -> str:
        return self.AGENCIA_PADRAO

    @property
    def titular(self) -> Cliente:
        return self._titular

    @property
    def saldo(self) -> Decimal:
        return self._saldo

    @property
    def historico(self) -> Historico:
        return self._historico

    def depositar(self, valor: Decimal) -> None:
        """
        Deposita um valor na conta.
        """
        self._validar_valor_positivo(valor)
        self._saldo += valor
        self._historico.adicionar("Depósito", valor)

    @abstractmethod
    def sacar(self, valor: Decimal) -> None:
        """
        Método abstrato para saque.

        Cada tipo de conta pode implementar regras próprias.
        """
        raise NotImplementedError

    def _debitar(self, valor: Decimal) -> None:
        """
        Método protegido para efetuar a baixa de saldo.

        Ele existe para ser reutilizado pelas subclasses.
        """
        self._validar_valor_positivo(valor)

        if valor > self._saldo:
            raise SaldoInsuficienteError("Saldo insuficiente para a operação.")

        self._saldo -= valor

    @staticmethod
    def _validar_valor_positivo(valor: Decimal) -> None:
        """
        Garante que o valor monetário seja positivo.
        """
        if valor <= Decimal("0.00"):
            raise ValorInvalidoError("O valor informado deve ser maior que zero.")

    def gerar_extrato(self) -> str:
        """
        Gera uma representação textual do extrato da conta.
        """
        linhas = []
        linhas.append("\n================ EXTRATO ================")
        linhas.append(f"Titular: {self.titular.identificador()}")
        linhas.append(f"Agência: {self.agencia}")
        linhas.append(f"Conta:   {self.numero}")
        linhas.append("-----------------------------------------")

        if not self.historico.lancamentos:
            linhas.append("Nenhuma movimentação realizada.")
        else:
            for item in self.historico.lancamentos:
                data = item.data_hora.strftime("%d/%m/%Y %H:%M:%S")
                linhas.append(f"{data} | {item.descricao:<10} | R$ {item.valor:.2f}")

        linhas.append("-----------------------------------------")
        linhas.append(f"Saldo atual: R$ {self.saldo:.2f}")
        linhas.append("=========================================")
        return "\n".join(linhas)

    def __str__(self) -> str:
        return (
            f"Agência: {self.agencia} | "
            f"Conta: {self.numero} | "
            f"Titular: {self.titular.identificador()} | "
            f"Saldo: R$ {self.saldo:.2f}"
        )


class ContaCorrente(Conta):
    """
    Conta corrente com regras adicionais para saque.

    Polimorfismo:
    - Sobrescreve o método 'sacar' da classe base.
    """
    def __init__(
        self,
        numero: int,
        titular: Cliente,
        limite_por_saque: Decimal = Decimal("500.00"),
        maximo_saques: int = 3,
    ) -> None:
        super().__init__(numero=numero, titular=titular)
        self._limite_por_saque = limite_por_saque
        self._maximo_saques = maximo_saques

    @property
    def limite_por_saque(self) -> Decimal:
        return self._limite_por_saque

    @property
    def maximo_saques(self) -> int:
        return self._maximo_saques

    def sacar(self, valor: Decimal) -> None:
        """
        Implementa as regras de saque da conta corrente.
        """
        self._validar_valor_positivo(valor)

        if valor > self._limite_por_saque:
            raise LimiteExcedidoError(
                f"O valor do saque excede o limite de R$ {self._limite_por_saque:.2f}."
            )

        if self.historico.contar_saques() >= self._maximo_saques:
            raise LimiteSaquesExcedidoError(
                f"O número máximo de saques ({self._maximo_saques}) foi atingido."
            )

        self._debitar(valor)
        self.historico.adicionar("Saque", valor)


# ============================================================
# OPERAÇÕES FINANCEIRAS
# ============================================================

class OperacaoFinanceira(ABC):
    """
    Classe abstrata para operações financeiras.

    Polimorfismo:
    - Depósito e Saque são operações diferentes que expõem o mesmo contrato.
    """
    def __init__(self, valor: Decimal) -> None:
        self._valor = valor

    @property
    def valor(self) -> Decimal:
        return self._valor

    @abstractmethod
    def executar(self, conta: Conta) -> None:
        """
        Executa a operação em uma conta.
        """
        raise NotImplementedError


class Deposito(OperacaoFinanceira):
    """
    Representa uma operação de depósito.
    """
    def executar(self, conta: Conta) -> None:
        conta.depositar(self.valor)


class Saque(OperacaoFinanceira):
    """
    Representa uma operação de saque.
    """
    def executar(self, conta: Conta) -> None:
        conta.sacar(self.valor)


# ============================================================
# FACHADA / SERVIÇO DE DOMÍNIO
# ============================================================

class Banco:
    """
    Orquestra clientes, contas e operações.

    Esta classe centraliza regras de uso da aplicação
    e evita espalhar lógica de negócio no menu.
    """
    def __init__(self, nome: str) -> None:
        self._nome = nome
        self._clientes: List[PessoaFisica] = []
        self._contas: List[Conta] = []
        self._sequencial_clientes = 1
        self._sequencial_contas = 1

    @property
    def nome(self) -> str:
        return self._nome

    def cadastrar_cliente_pf(
        self,
        nome: str,
        cpf: str,
        data_nascimento: str,
        endereco: Endereco,
    ) -> PessoaFisica:
        """
        Cadastra um novo cliente pessoa física.
        """
        if self.buscar_cliente_por_cpf(cpf) is not None:
            raise ClienteJaExisteError("Já existe um cliente cadastrado com este CPF.")

        cliente = PessoaFisica(
            codigo=self._sequencial_clientes,
            nome=nome,
            cpf=cpf,
            data_nascimento=data_nascimento,
            endereco=endereco,
        )
        self._clientes.append(cliente)
        self._sequencial_clientes += 1
        return cliente

    def buscar_cliente_por_cpf(self, cpf: str) -> Optional[PessoaFisica]:
        """
        Busca um cliente pelo CPF.
        """
        for cliente in self._clientes:
            if cliente.cpf == cpf:
                return cliente
        return None

    def abrir_conta_corrente(
        self,
        cpf: str,
        limite_por_saque: Decimal = Decimal("500.00"),
        maximo_saques: int = 3,
    ) -> ContaCorrente:
        """
        Abre uma conta corrente para um cliente existente.
        """
        cliente = self.buscar_cliente_por_cpf(cpf)
        if cliente is None:
            raise ClienteNaoEncontradoError("Cliente não encontrado para abertura de conta.")

        conta = ContaCorrente(
            numero=self._sequencial_contas,
            titular=cliente,
            limite_por_saque=limite_por_saque,
            maximo_saques=maximo_saques,
        )
        self._contas.append(conta)
        cliente.vincular_conta(conta)
        self._sequencial_contas += 1
        return conta

    def listar_contas(self) -> List[Conta]:
        """
        Retorna cópia da lista de contas cadastradas.
        """
        return list(self._contas)

    def recuperar_primeira_conta_do_cliente(self, cpf: str) -> Conta:
        """
        Recupera a primeira conta do cliente.

        Mantém simplicidade para o exercício.
        Em um sistema real, o ideal seria permitir escolher a conta.
        """
        cliente = self.buscar_cliente_por_cpf(cpf)
        if cliente is None:
            raise ClienteNaoEncontradoError("Cliente não encontrado.")

        if not cliente.contas:
            raise ContaNaoEncontradaError("O cliente não possui contas cadastradas.")

        return cliente.contas[0]


# ============================================================
# FUNÇÕES UTILITÁRIAS DE ENTRADA/SAÍDA
# ============================================================

def ler_decimal(mensagem: str) -> Decimal:
    """
    Lê um valor monetário do usuário e converte para Decimal.

    Decimal é preferível a float para dinheiro.
    """
    texto = input(mensagem).strip().replace(",", ".")
    try:
        valor = Decimal(texto).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise ValorInvalidoError("Valor monetário inválido.") from exc

    return valor


def montar_endereco() -> Endereco:
    """
    Coleta os dados do endereço.
    """
    logradouro = input("Logradouro: ").strip()
    numero = input("Número: ").strip()
    bairro = input("Bairro: ").strip()
    cidade = input("Cidade: ").strip()
    estado = input("Estado (sigla): ").strip().upper()

    return Endereco(
        logradouro=logradouro,
        numero=numero,
        bairro=bairro,
        cidade=cidade,
        estado=estado,
    )


def exibir_menu() -> str:
    """
    Exibe o menu principal e retorna a opção escolhida.
    """
    print("\n================ MENU ================")
    print("[1] Cadastrar cliente")
    print("[2] Abrir conta corrente")
    print("[3] Depositar")
    print("[4] Sacar")
    print("[5] Exibir extrato")
    print("[6] Listar contas")
    print("[0] Sair")
    return input("Escolha uma opção: ").strip()


# ============================================================
# CAMADA DE APLICAÇÃO / INTERFACE DE LINHA DE COMANDO
# ============================================================

class AplicacaoBancaria:
    """
    Responsável pela interação com o usuário em modo texto.

    Separação de responsabilidades:
    - Banco: regras do negócio
    - AplicacaoBancaria: interface com o usuário
    """
    def __init__(self) -> None:
        self._banco = Banco("Banco Python Orientado a Objetos")

    def executar(self) -> None:
        """
        Laço principal da aplicação.
        """
        while True:
            opcao = exibir_menu()

            try:
                if opcao == "1":
                    self._acao_cadastrar_cliente()

                elif opcao == "2":
                    self._acao_abrir_conta()

                elif opcao == "3":
                    self._acao_depositar()

                elif opcao == "4":
                    self._acao_sacar()

                elif opcao == "5":
                    self._acao_exibir_extrato()

                elif opcao == "6":
                    self._acao_listar_contas()

                elif opcao == "0":
                    print("Encerrando aplicação.")
                    break

                else:
                    print("Opção inválida.")

            except BancoErro as erro:
                print(f"Erro: {erro}")
            except Exception as erro:
                print(f"Erro inesperado: {erro}")

    def _acao_cadastrar_cliente(self) -> None:
        """
        Fluxo de cadastro de cliente.
        """
        print("\n--- Cadastro de Cliente ---")
        nome = input("Nome completo: ").strip()
        cpf = input("CPF: ").strip()
        data_nascimento = input("Data de nascimento (dd-mm-aaaa): ").strip()
        endereco = montar_endereco()

        cliente = self._banco.cadastrar_cliente_pf(
            nome=nome,
            cpf=cpf,
            data_nascimento=data_nascimento,
            endereco=endereco,
        )
        print(f"Cliente cadastrado com sucesso: {cliente.identificador()}")

    def _acao_abrir_conta(self) -> None:
        """
        Fluxo de abertura de conta corrente.
        """
        print("\n--- Abertura de Conta Corrente ---")
        cpf = input("CPF do titular: ").strip()

        conta = self._banco.abrir_conta_corrente(cpf=cpf)
        print(
            f"Conta criada com sucesso. Agência: {conta.agencia} | "
            f"Conta: {conta.numero}"
        )

    def _acao_depositar(self) -> None:
        """
        Fluxo de depósito.
        """
        print("\n--- Depósito ---")
        cpf = input("CPF do cliente: ").strip()
        valor = ler_decimal("Valor do depósito: R$ ")

        conta = self._banco.recuperar_primeira_conta_do_cliente(cpf)
        operacao = Deposito(valor)

        conta.titular.realizar_operacao(conta, operacao)
        print(f"Depósito realizado com sucesso. Saldo atual: R$ {conta.saldo:.2f}")

    def _acao_sacar(self) -> None:
        """
        Fluxo de saque.
        """
        print("\n--- Saque ---")
        cpf = input("CPF do cliente: ").strip()
        valor = ler_decimal("Valor do saque: R$ ")

        conta = self._banco.recuperar_primeira_conta_do_cliente(cpf)
        operacao = Saque(valor)

        conta.titular.realizar_operacao(conta, operacao)
        print(f"Saque realizado com sucesso. Saldo atual: R$ {conta.saldo:.2f}")

    def _acao_exibir_extrato(self) -> None:
        """
        Fluxo de exibição de extrato.
        """
        print("\n--- Extrato ---")
        cpf = input("CPF do cliente: ").strip()

        conta = self._banco.recuperar_primeira_conta_do_cliente(cpf)
        print(conta.gerar_extrato())

    def _acao_listar_contas(self) -> None:
        """
        Lista todas as contas existentes.
        """
        print("\n--- Contas Cadastradas ---")
        contas = self._banco.listar_contas()

        if not contas:
            print("Nenhuma conta cadastrada.")
            return

        for conta in contas:
            print(conta)


# ============================================================
# PONTO DE ENTRADA
# ============================================================

def main() -> None:
    """
    Função principal da aplicação.
    """
    app = AplicacaoBancaria()
    app.executar()


if __name__ == "__main__":
    main()