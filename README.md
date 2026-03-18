# Desafio DIO - Sistema Bancário com POO 

## Descrição

Este projeto é uma implementação de um sistema bancário simples utilizando **Programação Orientada a Objetos (POO)** em Python.

O objetivo é aplicar, na prática, conceitos fundamentais de POO como:

- Encapsulamento
- Herança
- Polimorfismo
- Classes Abstratas
- Interfaces (via Protocol)

---

## Conceitos Aplicados

### Encapsulamento
Os atributos das classes são protegidos (prefixo `_`) e acessados via propriedades (`@property`), garantindo controle sobre o estado interno.

---

### Herança
Permite reutilizar código e especializar comportamentos.

Exemplos:
- `PessoaFisica` herda de `Cliente`
- `ContaCorrente` herda de `Conta`

---

### Polimorfismo
Diferentes classes implementam o mesmo comportamento de formas distintas.

Exemplos:
- `Deposito` e `Saque` implementam `executar()`
- `ContaCorrente` sobrescreve `sacar()`

---

### Classes Abstratas
Definem contratos que devem ser implementados pelas subclasses.

Usadas em:
- `Cliente`
- `Conta`
- `OperacaoFinanceira`

---

### Interfaces (Protocol)
Python não possui interface nativa como Java, mas podemos usar `Protocol`.

Exemplo:
```python
class Registravel(Protocol):
    def executar(self, conta: "Conta") -> None:
        ...
```

---

## Estrutura do Sistema

- **Cliente** → Representa o titular da conta
- **Conta** → Classe base para contas bancárias
- **ContaCorrente** → Implementa regras específicas (limite e saques)
- **Operações** → Depósito e Saque
- **Histórico** → Registro de transações
- **Banco** → Orquestra clientes e contas
- **Aplicação CLI** → Interface via terminal

---

## Funcionalidades

- Cadastrar cliente
- Criar conta corrente
- Realizar depósito
- Realizar saque (com limite)
- Exibir extrato
- Listar contas

---

## Como Executar

### 1. Clone ou baixe o projeto

### 2. Execute o arquivo principal

```bash
python main.py
```

---

## Menu da Aplicação

```
[1] Cadastrar cliente
[2] Abrir conta corrente
[3] Depositar
[4] Sacar
[5] Exibir extrato
[6] Listar contas
[0] Sair
```

---

## Observações Técnicas

- Utiliza `Decimal` para evitar erros com valores monetários
- Separação clara entre:
  - regras de negócio
  - interface com usuário
