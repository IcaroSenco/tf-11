# TF 11 · Object Calisthenics na loja feia

Refatoração da `loja_feia.py` em passos pequenos, um commit por regra, conferindo a cada passo que `diff saida-original.txt saida-nova.txt` continua vazio.

## 1. Normalização

Normalizar é guardar cada informação num lugar só e fazer o resto apontar para ela. Na loja feia, os dados da Ana estavam copiados nos pedidos 1 e 3; se ela mudasse de rua, eu teria que lembrar de corrigir os dois. Agora existe um único objeto `Cliente` da Ana, e os dois pedidos apontam para ele. O mesmo vale para o `Produto` Fone, que tinha o preço repetido.

## 2. Obsessão por tipos primitivos

Como string, o CPF `"123"` passava pelo programa inteiro e só era barrado por uma função de validação separada. Virando a classe `Cpf`, a regra mora dentro dele: um CPF inválido nem chega a existir, e qualquer lugar que receba um `Cpf` já sabe que ele é válido. O `Dinheiro` guarda centavos inteiros porque float erra conta de centavos (0.1 + 0.2 não dá 0.3), e com inteiro a soma é sempre exata.

## 3. Diga, não pergunte

Antes, uma função de fora perguntava o status com `get_st()`, decidia e depois trocava com `set_st()`. Agora eu só digo `pedido.pagar()`, e o próprio pedido confere se está aberto e se tem itens. A regra ficou num lugar só, junto dos dados que ela usa, e ninguém de fora consegue deixar o pedido num estado errado.

## 4. Fail first

O hadouken estava na função `valida`, com quatro `if` um dentro do outro e um `else` para cada nível. Ele sumiu: cada classe de valor (`Email`, `Cpf`, `Cep`) testa o seu caso e levanta o erro logo de cara. Nos métodos `pagar()` e `cancelar()`, os casos que não podem acontecer saem primeiro com `return False`, e o caminho feliz fica no fim, sem `else`. O `if/elif/else` do desconto sobre a letra do tipo virou polimorfismo: `TipoNormal`, `TipoVip` e `TipoFuncionario` têm o mesmo método `desconto_sobre`, e cada um responde com a sua regra.

## 5. Modularização: as classes e a responsabilidade de cada uma

- `Cpf`: garante que o CPF tem 11 caracteres.
- `Email`: garante que o e-mail não é vazio e tem `@`.
- `Cep`: garante que o CEP tem 8 caracteres.
- `Dinheiro`: faz as contas em centavos e se imprime como `R$ 0.00`.
- `Status`: sabe se o pedido está aberto, pago ou cancelado e como isso se descreve.
- `Pessoa`: diz quem é o cliente (nome, CPF e e-mail).
- `Endereco`: diz onde o cliente mora (rua, cidade e CEP).
- `TipoNormal`, `TipoVip`, `TipoFuncionario`: cada um calcula o desconto do seu tipo de cliente.
- `Cliente`: junta pessoa, endereço e tipo, e repassa o cálculo do desconto ao tipo.
- `Produto`: guarda nome e preço e calcula o preço para uma quantidade.
- `ItemDoPedido`: liga um produto a uma quantidade e calcula o subtotal.
- `ItensDoPedido`: cuida da lista de itens de um pedido (adicionar, total, imprimir).
- `Pedido`: aplica as regras de pagar e cancelar e imprime o próprio resumo.
- `Pedidos`: cuida de todos os pedidos pelo número e faz o relatório, o arrecadado e a contagem de abertos.

## 6. Dívida técnica

Deixei duas dívidas conscientes. A primeira: `Pessoa` guarda o CPF e o e-mail, e `Endereco` guarda a rua e o CEP, mas o relatório não usa esses dados, então eles ficam guardados sem nenhum comportamento. Ficaram porque fazem parte do cliente e um sistema real vai precisar deles; o custo agora é só memória, e eu pagaria quando surgir a primeira funcionalidade que os use (nota fiscal, entrega), criando métodos para isso. A segunda: o `Status` ainda usa as letras `"A"`, `"P"` e `"C"` por dentro, e um código errado como `Status("X")` só quebra na hora de imprimir. Eu pagaria essa dívida trocando as letras por três classes de status, como fiz com os tipos de cliente. A regra mais difícil foi a Lei de Demeter: o relatório queria escrever `pedido.cliente.endereco.cidade`, e precisei fazer cada objeto saber se apresentar (`__str__`) para o pedido não atravessar o cliente.
