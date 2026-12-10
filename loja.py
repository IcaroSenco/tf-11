# Loja do TF 11, consertada passo a passo com as regras do Object Calisthenics.
# A saida tem que continuar IDENTICA a saida-original.txt.
# Rodar no terminal: python3 loja.py

# Responsabilidade: garantir que um CPF tem 11 caracteres. Um Cpf invalido
# nem chega a existir: o erro aparece na hora em que alguem tenta criar.
class Cpf:
    def __init__(self, numero):
        if len(numero) != 11:
            raise ValueError("cpf invalido")
        self._numero = numero


# Responsabilidade: garantir que um email nao e vazio e tem "@".
class Email:
    def __init__(self, endereco):
        if len(endereco) == 0:
            raise ValueError("email vazio")
        if "@" not in endereco:
            raise ValueError("email invalido")
        self._endereco = endereco


# Responsabilidade: garantir que um CEP tem 8 caracteres.
class Cep:
    def __init__(self, numero):
        if len(numero) != 8:
            raise ValueError("cep invalido")
        self._numero = numero


# Responsabilidade: fazer conta de dinheiro sem erro de arredondamento.
# Guarda CENTAVOS inteiros, porque float erra (0.1 + 0.2 nao da 0.3).
class Dinheiro:
    def __init__(self, centavos):
        self._centavos = centavos

    def somar(self, outro):
        return Dinheiro(self._centavos + outro._centavos)

    def subtrair(self, outro):
        return Dinheiro(self._centavos - outro._centavos)

    def multiplicar(self, quantidade):
        return Dinheiro(self._centavos * quantidade)

    def percentual(self, porcentagem):
        return Dinheiro(round(self._centavos * porcentagem / 100))

    def __str__(self):
        reais = self._centavos // 100
        centavos = self._centavos % 100
        return "R$ " + str(reais) + "." + str(centavos).zfill(2)


# Responsabilidade: saber em que situacao o pedido esta e como isso se descreve.
class Status:
    DESCRICOES = {"A": "aberto", "P": "pago", "C": "cancelado"}

    def __init__(self, codigo):
        self._codigo = codigo

    def esta_aberto(self):
        return self._codigo == "A"

    def esta_pago(self):
        return self._codigo == "P"

    def descrever(self):
        return Status.DESCRICOES[self._codigo]


# Responsabilidade: dizer QUEM e a pessoa (nome, cpf e email).
class Pessoa:
    def __init__(self, nome, cpf, email):
        self.nome = nome
        self.cpf = cpf
        self.email = email


# Responsabilidade: dizer ONDE a pessoa mora (rua, cidade e cep).
class Endereco:
    def __init__(self, rua, cidade, cep):
        self.rua = rua
        self.cidade = cidade
        self.cep = cep


# Responsabilidade: juntar a pessoa, o endereco e o tipo do cliente.
# Os pedidos apontam para ele, em vez de copiar os dados.
class Cliente:
    def __init__(self, pessoa, endereco, tipo):
        self.pessoa = pessoa
        self.endereco = endereco
        self.tipo = tipo      # tipo do cliente: "N" normal, "V" vip, "F" funcionario


# Responsabilidade: guardar o nome e o preco de um produto, num lugar so.
class Produto:
    def __init__(self, nome, preco):
        self.nome = nome
        self.preco = preco


# Responsabilidade: dizer qual produto entrou no pedido e em que quantidade.
class ItemDoPedido:
    def __init__(self, produto, quantidade):
        self.produto = produto
        self.quantidade = quantidade


# Responsabilidade: cuidar da lista de itens de UM pedido. E a unica coisa
# que ela guarda, e ninguem de fora recebe a lista crua.
class ItensDoPedido:
    def __init__(self):
        self._itens = []

    def adicionar(self, item):
        self._itens.append(item)

    def esta_vazia(self):
        return len(self._itens) == 0

    def calcular_total(self):
        total = Dinheiro(0)
        for item in self._itens:
            total = total.somar(item.produto.preco.multiplicar(item.quantidade))
        return total

    def imprimir(self):
        for item in self._itens:
            print("  ", item.quantidade, "x", item.produto.nome, "=", item.produto.preco.multiplicar(item.quantidade))


# Responsabilidade: juntar o cliente, os itens comprados e o status da compra.
class Pedido:
    def __init__(self, cliente):
        self.cliente = cliente
        self.itens = ItensDoPedido()
        self.status = Status("A")

    def get_status(self):
        return self.status

    def set_status(self, novo_status):
        self.status = novo_status


# Responsabilidade: cuidar de todos os pedidos da loja, guardados num
# dicionario numero -> pedido. O numero mora na chave, e nao no pedido.
class Pedidos:
    def __init__(self):
        self._pedidos = {}

    def criar(self, numero, cliente):
        pedido = Pedido(cliente)
        self._pedidos[numero] = pedido
        return pedido

    def imprimir_relatorio(self):
        for numero, pedido in self._pedidos.items():
            print("Pedido", numero, "-", pedido.cliente.pessoa.nome, "-", pedido.cliente.endereco.cidade)
            print("  status:", pedido.get_status().descrever())
            pedido.itens.imprimir()
            if not pedido.itens.esta_vazia():
                total = pedido.itens.calcular_total()
                print("  total:", total, "| desconto:", calcular_desconto(pedido.cliente.tipo, total), "| a pagar:", calcular_valor_a_pagar(pedido))

    def calcular_arrecadado(self):
        total = Dinheiro(0)
        for pedido in self._pedidos.values():
            if pedido.get_status().esta_pago():
                total = total.somar(calcular_valor_a_pagar(pedido))
        return total

    def contar_abertos(self):
        quantidade = 0
        for pedido in self._pedidos.values():
            if pedido.get_status().esta_aberto():
                quantidade = quantidade + 1
        return quantidade


def calcular_desconto(tipo, total):
    if tipo == "V":
        desconto = total.percentual(10)
    elif tipo == "F":
        desconto = total.percentual(20)
    else:
        desconto = Dinheiro(0)
    return desconto


def calcular_valor_a_pagar(pedido):
    total = pedido.itens.calcular_total()
    return total.subtrair(calcular_desconto(pedido.cliente.tipo, total))


def pagar(pedido):
    if pedido.get_status().esta_aberto():
        if not pedido.itens.esta_vazia():
            pedido.set_status(Status("P"))
            return True
        else:
            return False
    else:
        return False


def cancelar(pedido):
    if pedido.get_status().esta_aberto():
        pedido.set_status(Status("C"))
        return True
    else:
        return False


# --- o roteiro da loja (a saida tem que continuar identica) --------------------
pedidos = Pedidos()

caderno = Produto("Caderno", Dinheiro(1550))
caneta = Produto("Caneta", Dinheiro(250))
livro = Produto("Livro", Dinheiro(8950))
fone = Produto("Fone", Dinheiro(6000))

# Os dados invalidos agora estouram na criacao do Cpf, do Email ou do Cep.
ana = Cliente(Pessoa("Ana Souza", Cpf("12345678901"), Email("ana@mail.com")), Endereco("Rua das Flores, 10", "Sorocaba", Cep("18010000")), "V")
pedido_da_ana = pedidos.criar(1, ana)
pedido_da_ana.itens.adicionar(ItemDoPedido(caderno, 2))
pedido_da_ana.itens.adicionar(ItemDoPedido(caneta, 5))

try:
    bruno = Cliente(Pessoa("Bruno Lima", Cpf("123"), Email("bruno@mail.com")), Endereco("Av. Central, 200", "Votorantim", Cep("18110000")), "N")
    pedidos.criar(2, bruno)
except ValueError as erro:
    print("pedido", 2, "recusado:", erro)

segundo_pedido_da_ana = pedidos.criar(3, ana)
segundo_pedido_da_ana.itens.adicionar(ItemDoPedido(livro, 1))

try:
    carla = Cliente(Pessoa("Carla Dias", Cpf("98765432100"), Email("carla.mail.com")), Endereco("Rua do Sol, 55", "Sorocaba", Cep("18020000")), "F")
    pedidos.criar(4, carla)
except ValueError as erro:
    print("pedido", 4, "recusado:", erro)

diego = Cliente(Pessoa("Diego Rocha", Cpf("11122233344"), Email("diego@mail.com")), Endereco("Rua Nova, 7", "Itu", Cep("13300000")), "N")
pedido_do_diego = pedidos.criar(5, diego)

eva = Cliente(Pessoa("Eva Nunes", Cpf("55566677788"), Email("eva@mail.com")), Endereco("Alameda Azul, 1", "Itu", Cep("13300001")), "F")
pedido_da_eva = pedidos.criar(6, eva)
pedido_da_eva.itens.adicionar(ItemDoPedido(fone, 1))

try:
    fabio = Cliente(Pessoa("Fabio Costa", Cpf("99988877766"), Email("fabio@mail.com")), Endereco("Rua Velha, 3", "Itu", Cep("123")), "N")
    pedidos.criar(7, fabio)
except ValueError as erro:
    print("pedido", 7, "recusado:", erro)

gil = Cliente(Pessoa("Gil Alves", Cpf("44455566677"), Email("gil@mail.com")), Endereco("Rua do Meio, 9", "Sorocaba", Cep("18030000")), "N")
pedido_do_gil = pedidos.criar(8, gil)
pedido_do_gil.itens.adicionar(ItemDoPedido(fone, 2))

print("pagar 1:", pagar(pedido_da_ana))
print("pagar 3:", pagar(segundo_pedido_da_ana))
print("pagar 5:", pagar(pedido_do_diego))
print("pagar 6:", pagar(pedido_da_eva))
print("cancelar 5:", cancelar(pedido_do_diego))
print("cancelar 1:", cancelar(pedido_da_ana))

pedidos.imprimir_relatorio()
print("arrecadado:", pedidos.calcular_arrecadado())
print("abertos:", pedidos.contar_abertos())
