# Loja do TF 11, consertada passo a passo com as regras do Object Calisthenics.
# A saida tem que continuar IDENTICA a saida-original.txt.
# Rodar no terminal: python3 loja.py


# Responsabilidade: garantir que um CPF tem 11 caracteres. Um Cpf invalido
# nem chega a existir: o erro aparece na hora em que alguem tenta criar.
class Cpf:
    def __init__(self, numero):
        if len(numero) != 11:
            raise ValueError("cpf invalido")
        self.__numero = numero


# Responsabilidade: garantir que um email nao e vazio e tem "@".
class Email:
    def __init__(self, endereco):
        if len(endereco) == 0:
            raise ValueError("email vazio")
        if "@" not in endereco:
            raise ValueError("email invalido")
        self.__endereco = endereco


# Responsabilidade: garantir que um CEP tem 8 caracteres.
class Cep:
    def __init__(self, numero):
        if len(numero) != 8:
            raise ValueError("cep invalido")
        self.__numero = numero


# Responsabilidade: fazer conta de dinheiro sem erro de arredondamento.
# Guarda CENTAVOS inteiros, porque float erra (0.1 + 0.2 nao da 0.3).
class Dinheiro:
    def __init__(self, centavos):
        self.__centavos = centavos

    # Dentro da propria classe Dinheiro posso ler os centavos do outro valor.
    def somar(self, outro):
        return Dinheiro(self.__centavos + outro.__centavos)

    def subtrair(self, outro):
        return Dinheiro(self.__centavos - outro.__centavos)

    def multiplicar(self, quantidade):
        return Dinheiro(self.__centavos * quantidade)

    def percentual(self, porcentagem):
        return Dinheiro(round(self.__centavos * porcentagem / 100))

    def __str__(self):
        reais = self.__centavos // 100
        centavos = self.__centavos % 100
        return "R$ " + str(reais) + "." + str(centavos).zfill(2)


# Responsabilidade: saber em que situacao o pedido esta e como isso se descreve.
class Status:
    __DESCRICOES = {"A": "aberto", "P": "pago", "C": "cancelado"}

    def __init__(self, codigo):
        self.__codigo = codigo

    def esta_aberto(self):
        return self.__codigo == "A"

    def esta_pago(self):
        return self.__codigo == "P"

    def __str__(self):
        return Status.__DESCRICOES[self.__codigo]


# Responsabilidade: dizer QUEM e a pessoa (nome, cpf e email).
class Pessoa:
    def __init__(self, nome, cpf, email):
        self.__nome = nome
        self.__cpf = cpf
        self.__email = email

    def __str__(self):
        return self.__nome


# Responsabilidade: dizer ONDE a pessoa mora (rua, cidade e cep).
class Endereco:
    def __init__(self, rua, cidade, cep):
        self.__rua = rua
        self.__cidade = cidade
        self.__cep = cep

    def __str__(self):
        return self.__cidade


# Responsabilidade: dar o desconto do cliente normal (nenhum).
# Os tres tipos tem o mesmo metodo, cada um com a sua regra (polimorfismo):
# no lugar do if/elif sobre uma letra, o objeto certo responde.
class TipoNormal:
    def desconto_sobre(self, valor):
        return Dinheiro(0)


# Responsabilidade: dar o desconto do cliente vip (10%).
class TipoVip:
    def desconto_sobre(self, valor):
        return valor.percentual(10)


# Responsabilidade: dar o desconto do funcionario (20%).
class TipoFuncionario:
    def desconto_sobre(self, valor):
        return valor.percentual(20)


# Responsabilidade: juntar a pessoa, o endereco e o tipo do cliente, e
# responder pelo desconto que esse tipo de cliente ganha.
class Cliente:
    def __init__(self, pessoa, endereco, tipo):
        self.__pessoa = pessoa
        self.__endereco = endereco
        self.__tipo = tipo    # TipoNormal, TipoVip ou TipoFuncionario

    # Nao decide nada: so repassa para o tipo, que sabe a propria regra.
    def desconto_sobre(self, valor):
        return self.__tipo.desconto_sobre(valor)

    # Cada objeto responde pelo seu pedaco: a pessoa diz o nome e o
    # endereco diz a cidade. Ninguem atravessa dois objetos de uma vez.
    def __str__(self):
        return str(self.__pessoa) + " - " + str(self.__endereco)


# Responsabilidade: guardar o nome e o preco de um produto, num lugar so.
class Produto:
    def __init__(self, nome, preco):
        self.__nome = nome
        self.__preco = preco

    def preco_para(self, quantidade):
        return self.__preco.multiplicar(quantidade)

    def __str__(self):
        return self.__nome


# Responsabilidade: dizer qual produto entrou no pedido e em que quantidade.
class ItemDoPedido:
    def __init__(self, produto, quantidade):
        self.__produto = produto
        self.__quantidade = quantidade

    def calcular_subtotal(self):
        return self.__produto.preco_para(self.__quantidade)

    def imprimir(self):
        print("  ", self.__quantidade, "x", self.__produto, "=", self.calcular_subtotal())


# Responsabilidade: cuidar da lista de itens de UM pedido. E a unica coisa
# que ela guarda, e ninguem de fora recebe a lista crua.
class ItensDoPedido:
    def __init__(self):
        self.__itens = []

    def adicionar(self, item):
        self.__itens.append(item)

    def esta_vazia(self):
        return len(self.__itens) == 0

    def calcular_total(self):
        total = Dinheiro(0)
        for item in self.__itens:
            total = total.somar(item.calcular_subtotal())
        return total

    def imprimir(self):
        for item in self.__itens:
            item.imprimir()


# Responsabilidade: juntar o cliente, os itens comprados e o status da compra,
# e aplicar as regras de pagar e cancelar (diga, nao pergunte).
class Pedido:
    def __init__(self, cliente):
        self.__cliente = cliente
        self.__itens = ItensDoPedido()
        self.__status = Status("A")

    def adicionar(self, produto, quantidade):
        self.__itens.adicionar(ItemDoPedido(produto, quantidade))

    # Fail first: trata primeiro os casos em que nao pode pagar e sai cedo.
    def pagar(self):
        if not self.__status.esta_aberto():
            return False
        if self.__itens.esta_vazia():
            return False
        self.__status = Status("P")
        return True

    # So cancela pedido aberto; qualquer outro caso sai cedo com False.
    def cancelar(self):
        if not self.__status.esta_aberto():
            return False
        self.__status = Status("C")
        return True

    def esta_aberto(self):
        return self.__status.esta_aberto()

    def esta_pago(self):
        return self.__status.esta_pago()

    def calcular_valor_a_pagar(self):
        total = self.__itens.calcular_total()
        return total.subtrair(self.__cliente.desconto_sobre(total))

    def imprimir(self, numero):
        print("Pedido", numero, "-", self.__cliente)
        print("  status:", self.__status)
        self.__itens.imprimir()
        self.__imprimir_totais()

    # Pedido sem item nao tem linha de total: sai cedo.
    def __imprimir_totais(self):
        if self.__itens.esta_vazia():
            return
        total = self.__itens.calcular_total()
        desconto = self.__cliente.desconto_sobre(total)
        print("  total:", total, "| desconto:", desconto, "| a pagar:", total.subtrair(desconto))


# Responsabilidade: cuidar de todos os pedidos da loja, guardados num
# dicionario numero -> pedido. O numero mora na chave, e nao no pedido.
class Pedidos:
    def __init__(self):
        self.__pedidos = {}

    def criar(self, numero, cliente):
        pedido = Pedido(cliente)
        self.__pedidos[numero] = pedido
        return pedido

    def imprimir_relatorio(self):
        for numero, pedido in self.__pedidos.items():
            pedido.imprimir(numero)

    # Um nivel so: o filtro dos pagos foi extraido para outro metodo.
    def calcular_arrecadado(self):
        total = Dinheiro(0)
        for pedido in self.__pedidos_pagos():
            total = total.somar(pedido.calcular_valor_a_pagar())
        return total

    def __pedidos_pagos(self):
        return [pedido for pedido in self.__pedidos.values() if pedido.esta_pago()]

    def contar_abertos(self):
        return len([pedido for pedido in self.__pedidos.values() if pedido.esta_aberto()])


# Tenta montar o cliente e abrir o pedido. Se algum dado for invalido, o
# Cpf, o Email ou o Cep levantam ValueError e o pedido e recusado.
def abrir_pedido(pedidos, numero, montar_cliente):
    try:
        cliente = montar_cliente()
    except ValueError as erro:
        print("pedido", numero, "recusado:", erro)
        return None
    return pedidos.criar(numero, cliente)


# --- o roteiro da loja (a saida tem que continuar identica) --------------------
pedidos = Pedidos()

caderno = Produto("Caderno", Dinheiro(1550))
caneta = Produto("Caneta", Dinheiro(250))
livro = Produto("Livro", Dinheiro(8950))
fone = Produto("Fone", Dinheiro(6000))

# A Ana e criada uma vez so: os pedidos 1 e 3 apontam para o MESMO objeto.
ana = Cliente(Pessoa("Ana Souza", Cpf("12345678901"), Email("ana@mail.com")), Endereco("Rua das Flores, 10", "Sorocaba", Cep("18010000")), TipoVip())

pedido_da_ana = abrir_pedido(pedidos, 1, lambda: ana)
pedido_da_ana.adicionar(caderno, 2)
pedido_da_ana.adicionar(caneta, 5)

abrir_pedido(pedidos, 2, lambda: Cliente(Pessoa("Bruno Lima", Cpf("123"), Email("bruno@mail.com")), Endereco("Av. Central, 200", "Votorantim", Cep("18110000")), TipoNormal()))

segundo_pedido_da_ana = abrir_pedido(pedidos, 3, lambda: ana)
segundo_pedido_da_ana.adicionar(livro, 1)

abrir_pedido(pedidos, 4, lambda: Cliente(Pessoa("Carla Dias", Cpf("98765432100"), Email("carla.mail.com")), Endereco("Rua do Sol, 55", "Sorocaba", Cep("18020000")), TipoFuncionario()))

pedido_do_diego = abrir_pedido(pedidos, 5, lambda: Cliente(Pessoa("Diego Rocha", Cpf("11122233344"), Email("diego@mail.com")), Endereco("Rua Nova, 7", "Itu", Cep("13300000")), TipoNormal()))

pedido_da_eva = abrir_pedido(pedidos, 6, lambda: Cliente(Pessoa("Eva Nunes", Cpf("55566677788"), Email("eva@mail.com")), Endereco("Alameda Azul, 1", "Itu", Cep("13300001")), TipoFuncionario()))
pedido_da_eva.adicionar(fone, 1)

abrir_pedido(pedidos, 7, lambda: Cliente(Pessoa("Fabio Costa", Cpf("99988877766"), Email("fabio@mail.com")), Endereco("Rua Velha, 3", "Itu", Cep("123")), TipoNormal()))

pedido_do_gil = abrir_pedido(pedidos, 8, lambda: Cliente(Pessoa("Gil Alves", Cpf("44455566677"), Email("gil@mail.com")), Endereco("Rua do Meio, 9", "Sorocaba", Cep("18030000")), TipoNormal()))
pedido_do_gil.adicionar(fone, 2)

print("pagar 1:", pedido_da_ana.pagar())
print("pagar 3:", segundo_pedido_da_ana.pagar())
print("pagar 5:", pedido_do_diego.pagar())
print("pagar 6:", pedido_da_eva.pagar())
print("cancelar 5:", pedido_do_diego.cancelar())
print("cancelar 1:", pedido_da_ana.cancelar())

pedidos.imprimir_relatorio()
print("arrecadado:", pedidos.calcular_arrecadado())
print("abertos:", pedidos.contar_abertos())
