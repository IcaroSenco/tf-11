# Loja do TF 11, consertada passo a passo com as regras do Object Calisthenics.
# A saida tem que continuar IDENTICA a saida-original.txt.
# Rodar no terminal: python3 loja.py

pedidos = []                  # todos os pedidos da loja: lista solta, global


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


# Responsabilidade: guardar os dados de UM cliente, num lugar so.
class Cliente:
    def __init__(self, nome, cpf, email, rua, cidade, cep, tipo):
        self.nome = nome
        self.cpf = cpf
        self.email = email
        self.rua = rua
        self.cidade = cidade
        self.cep = cep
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


# Responsabilidade: juntar o cliente, os itens comprados e o status da compra.
class Pedido:
    def __init__(self, numero, cliente):
        self.numero = numero
        self.cliente = cliente
        self.itens = []
        self.status = Status("A")

    def get_status(self):
        return self.status

    def set_status(self, novo_status):
        self.status = novo_status


def novo_pedido(numero, cliente):
    pedido = Pedido(numero, cliente)
    pedidos.append(pedido)
    return pedido


def adicionar_item(pedido, produto, quantidade):
    pedido.itens.append(ItemDoPedido(produto, quantidade))


def calcular_total(pedido):
    total = Dinheiro(0)
    for item in pedido.itens:
        total = total.somar(item.produto.preco.multiplicar(item.quantidade))
    return total


def calcular_desconto(tipo, total):
    if tipo == "V":
        desconto = total.percentual(10)
    elif tipo == "F":
        desconto = total.percentual(20)
    else:
        desconto = Dinheiro(0)
    return desconto


def calcular_valor_a_pagar(pedido):
    total = calcular_total(pedido)
    return total.subtrair(calcular_desconto(pedido.cliente.tipo, total))


def pagar(pedido):
    if pedido.get_status().esta_aberto():
        if len(pedido.itens) > 0:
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


def relatorio():
    for pedido in pedidos:
        print("Pedido", pedido.numero, "-", pedido.cliente.nome, "-", pedido.cliente.cidade)
        print("  status:", pedido.get_status().descrever())
        for item in pedido.itens:
            print("  ", item.quantidade, "x", item.produto.nome, "=", item.produto.preco.multiplicar(item.quantidade))
        if len(pedido.itens) > 0:
            total = calcular_total(pedido)
            print("  total:", total, "| desconto:", calcular_desconto(pedido.cliente.tipo, total), "| a pagar:", calcular_valor_a_pagar(pedido))


def calcular_arrecadado():
    total = Dinheiro(0)
    for pedido in pedidos:
        if pedido.get_status().esta_pago():
            total = total.somar(calcular_valor_a_pagar(pedido))
    return total


def contar_abertos():
    quantidade = 0
    for pedido in pedidos:
        if pedido.get_status().esta_aberto():
            quantidade = quantidade + 1
    return quantidade


# --- o roteiro da loja (a saida tem que continuar identica) --------------------
caderno = Produto("Caderno", Dinheiro(1550))
caneta = Produto("Caneta", Dinheiro(250))
livro = Produto("Livro", Dinheiro(8950))
fone = Produto("Fone", Dinheiro(6000))

# Os dados invalidos agora estouram na criacao do Cpf, do Email ou do Cep.
ana = Cliente("Ana Souza", Cpf("12345678901"), Email("ana@mail.com"), "Rua das Flores, 10", "Sorocaba", Cep("18010000"), "V")
pedido_da_ana = novo_pedido(1, ana)
adicionar_item(pedido_da_ana, caderno, 2)
adicionar_item(pedido_da_ana, caneta, 5)

try:
    bruno = Cliente("Bruno Lima", Cpf("123"), Email("bruno@mail.com"), "Av. Central, 200", "Votorantim", Cep("18110000"), "N")
    novo_pedido(2, bruno)
except ValueError as erro:
    print("pedido", 2, "recusado:", erro)

segundo_pedido_da_ana = novo_pedido(3, ana)
adicionar_item(segundo_pedido_da_ana, livro, 1)

try:
    carla = Cliente("Carla Dias", Cpf("98765432100"), Email("carla.mail.com"), "Rua do Sol, 55", "Sorocaba", Cep("18020000"), "F")
    novo_pedido(4, carla)
except ValueError as erro:
    print("pedido", 4, "recusado:", erro)

diego = Cliente("Diego Rocha", Cpf("11122233344"), Email("diego@mail.com"), "Rua Nova, 7", "Itu", Cep("13300000"), "N")
pedido_do_diego = novo_pedido(5, diego)

eva = Cliente("Eva Nunes", Cpf("55566677788"), Email("eva@mail.com"), "Alameda Azul, 1", "Itu", Cep("13300001"), "F")
pedido_da_eva = novo_pedido(6, eva)
adicionar_item(pedido_da_eva, fone, 1)

try:
    fabio = Cliente("Fabio Costa", Cpf("99988877766"), Email("fabio@mail.com"), "Rua Velha, 3", "Itu", Cep("123"), "N")
    novo_pedido(7, fabio)
except ValueError as erro:
    print("pedido", 7, "recusado:", erro)

gil = Cliente("Gil Alves", Cpf("44455566677"), Email("gil@mail.com"), "Rua do Meio, 9", "Sorocaba", Cep("18030000"), "N")
pedido_do_gil = novo_pedido(8, gil)
adicionar_item(pedido_do_gil, fone, 2)

print("pagar 1:", pagar(pedido_da_ana))
print("pagar 3:", pagar(segundo_pedido_da_ana))
print("pagar 5:", pagar(pedido_do_diego))
print("pagar 6:", pagar(pedido_da_eva))
print("cancelar 5:", cancelar(pedido_do_diego))
print("cancelar 1:", cancelar(pedido_da_ana))

relatorio()
print("arrecadado:", calcular_arrecadado())
print("abertos:", contar_abertos())
