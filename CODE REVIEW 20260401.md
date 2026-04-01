# Code Review, ecommerce-api-study

---

## 1. Observações Gerais

### ✅ Pontos Positivos

**Arquitetura limpa e bem definida**
Cara, parabéns de verdade aqui. Você separou o projeto em quatro camadas bem definidas, `domain`, `infrastructure`, `application` e `presentation`, e manteve a coerência por todo o projeto. Isso é algo que muita gente só aprende depois de muito tempo quebrando código em projetos maiores. Você já chegou lá antes. Sério, isso faz uma diferença enorme na manutenibilidade do código no futuro.

**Hierarquia de exceções bem pensada**
O arquivo `app/domain/exceptions.py` está muito bem construído. Você criou uma `AppError` base, criou categorias HTTP (`NotFoundError`, `ConflictError`, `ValidationError`) e depois as exceções específicas de domínio (ex: `CartNotFoundError`, `ProductOutOfStockError`). Isso segue o Open/Closed Principle do SOLID: pra adicionar um novo tipo de erro, você apenas cria uma nova subclasse, sem mexer no handler global do `app/main.py`. 

**Handler global de erros no `app/main.py`**
O `@app.exception_handler(AppError)` nas linhas 24,33 do `app/main.py` é exatamente o jeito certo de fazer isso. Nenhum router precisa saber como formatar um erro, e o handler centraliza 100% da lógica de resposta de erro. Ponto muito bom.

**Validação de entrada com Pydantic e `Field`**
Nos schemas, o uso de `Field` com `min_length`, `max_length`, `gt`, `ge` e `pattern` está correto. Você está aproveitando bem o que o FastAPI/Pydantic oferece nativamente. Campo de email com regex no `client_schema.py` (linha 8), preço com `gt=0` e estoque com `ge=0` no `product_schema.py` (linhas 9,10), tudo isso é validação que não precisa ir para a camada de serviço.

**Uso de Use Cases com responsabilidade única**
Cada Use Case tem um `execute()` claro e faz uma única coisa. Isso é Single Responsibility Principle funcionando na prática. O `CreateOrderUseCase` em `app/application/use_cases/order/create_order.py` é o exemplo mais elaborado e ainda assim está legível.

**Testes de integração organizados e com reset de estado**
Você escreveu testes para todos os módulos e o uso de `@pytest.fixture(autouse=True)` para resetar o estado antes de cada teste mostra maturidade. O padrão dos helpers `_create_client()`, `_create_product()` nos arquivos de teste é inteligente e evita repetição (DRY aplicado nos testes).

**`build_error_response_doc` com variadic args**
O utilitário em `app/presentation/docs/error_responses.py` usando `*errors: type[AppError]` é uma solução elegante para documentar erros no Swagger sem repetição. Bem pensado.

---

### ⚠️ Pontos de Melhoria

**IDs globais com `global` em módulos separados, risco sério de colisão**

Em `app/infrastructure/client_repository.py` (linha 5), `product_repository.py` (linha 5), `cart_repository.py` (linha 11) e `order_repository.py` (linha 6), você define `_id_counter: int = 0` como variável global de módulo.

O problema é que cada repositório tem o seu próprio contador, então nenhum ID vai colidir entre entidades diferentes, até aí, ok. Mas o design tem uma fragilidade: o contador fica no escopo do módulo, sem nenhum encapsulamento. Os testes precisam acessar ele diretamente (ex: `client_repository._id_counter = 0`) para resetar, o que é um sinal de que o estado interno vazou pra fora da classe.

Uma solução mais limpa seria encapsular esse contador como atributo de classe ou de instância, ou, já que é in-memory, criar um método `reset()` no repositório que os testes possam chamar de forma explícita.

**`global` keyword dentro de métodos, isso é um code smell**

Ainda sobre os contadores: em `client_repository.py` linhas 9,11:

```python
def create(self, client: Client) -> Client:
    global _id_counter
    _id_counter += 1
```

Usar `global` dentro de método de instância é geralmente um sinal de que o estado deveria estar na classe e não no módulo. Se você um dia quiser ter mais de uma instância do `ClientRepository` (pra um contexto de tenant, por exemplo), o contador global vai ser um problema real.

**`OrderRepository` instanciando `ProductRepository` internamente, violação de SRP e DIP**

No `app/infrastructure/order_repository.py`, linhas 14 e 21:

```python
product_repository = ProductRepository()
...
product_repository.remove_stock_for_order(item.product_id, item.quantity)
```

O `OrderRepository` não deveria conhecer o `ProductRepository`. Um repositório cuida da persistência de uma única entidade. A lógica de "ao criar um pedido, baixar o estoque do produto" é **regra de negócio**, e deveria estar no Use Case `CreateOrderUseCase`. O repository estar chamando outro repository é uma violação do Single Responsibility Principle e do Dependency Inversion Principle.

**`if/else` desnecessário após `raise`, ausência de guard clauses**

No `app/infrastructure/product_repository.py`, linhas 32,37:

```python
if product.stock + quantity_variation < 0:
    raise ProductAdjustError()

else:
    product.stock += quantity_variation
    return product
```

Quando você tem um `raise` no `if`, o `else` é completamente desnecessário. O código após o `if` never executes se a condição for verdadeira. O padrão de guard clause indica que você deveria remover o `else` e deixar o caminho feliz sem indentação extra:

```python
if product.stock + quantity_variation < 0:
    raise ProductAdjustError()

product.stock += quantity_variation
return product
```

O mesmo padrão aparece nos arquivos `cart_repository.py` linhas 52,62 com o encadeamento de `if/elif/else`.

**`AddCartItemRequest` aceita `unit_price` vindo do cliente, isso é um problema de segurança**

No `app/presentation/schema/cart_schema.py` linha 1 e no `add_product_to_cart.py` linhas 12,16:

```python
new_item = CartItem(
    product_id=data.product_id,
    quantity=data.quantity,
    unit_price=data.unit_price,  # <-- vindo do request!
)
```

O preço do produto está sendo enviado pelo próprio cliente na requisição. Isso significa que qualquer pessoa pode mandar `unit_price: 0.01` e criar um item no carrinho com preço artificialmente baixo. O preço deveria ser sempre buscado do repositório de produtos, nunca aceito como input do usuário.

**`validate_items` lança `ProductOutOfStockError` pra produto `locked`**

No `app/application/use_cases/order/create_order.py`, linhas 83,84:

```python
if products[item.product_id].locked:
    raise ProductOutOfStockError()
```

O produto está `locked`, mas o erro lançado é `ProductOutOfStockError`. Esses são dois cenários diferentes: produto sem estoque e produto travado por outra operação. O erro deveria ser um específico (ex: `ProductLockedError` ou `ProductUnavailableError`) para que quem consome a API saiba distinguir os dois casos.

**`ListOrderUseCase.execute()` tem tipo de retorno errado**

No `app/application/use_cases/order/list_order.py`, linha 8:

```python
def execute(self) -> None:
    return self.order_repository.list_all()
```

O tipo de retorno está declarado como `-> None`, mas a função retorna uma lista de `Order`. Isso vai fazer o mypy reclamar, é uma inconsistência, e pode confundir qualquer pessoa que leia o código. O correto seria `-> list[Order]`.

**`DeleteClientUseCase` tem tipo de retorno enganoso**

No `app/application/use_cases/client/delete_client.py`, linha 9:

```python
def execute(self, client_id: int) -> Client:
    return self.client_repository.delete(client_id)
```

O `delete()` do repositório retorna `bool` (linha 31 de `client_repository.py`), mas o Use Case declara que retorna `Client`. O tipo está errado. E o router na linha 49 de `client_router.py` declara `-> None` e não usa o retorno, o que está correto para um `204 No Content`, mas o type hint do Use Case continua enganando quem ler.

**`CartItem` e `OrderItem` são idênticos, violação de DRY no domínio**

Compare `app/domain/entities/cart_item.py`:
```python
class CartItem(BaseModel):
    product_id: int
    quantity: int
    unit_price: float
```

com `app/domain/entities/order_item.py`:
```python
class OrderItem(BaseModel):
    product_id: int
    quantity: int
    unit_price: float
```

São exatamente a mesma estrutura. Faz sentido ter entidades separadas se há intenção de divergirem no futuro (ex: `CartItem` pode ganhar campo `added_at`, `OrderItem` pode ganhar `discount_applied`), mas nesse estado atual são duplicações sem motivo. Pelo menos documentar o porquê da separação seria importante.

**`cart_item.unit_price` não está na resposta da API, mas `unit_price` está em `CartItemResponse`**

No `app/presentation/schema/cart_schema.py`, `CartItemResponse` não inclui `unit_price`. Mas no `test_cart_routes.py` linha 115, o teste assert inclui `unit_price` na resposta:
```python
"items": [{"product_id": product_id, "quantity": 2, "unit_price": 3000.0}]
```

Isso só funciona porque o Pydantic serializa todos os campos da entidade. Mas como a `CartItemResponse` (linha 19,23) não declara `unit_price`, esse campo *não deveria aparecer* na resposta. Vai depender de como o FastAPI faz a serialização, isso é um comportamento frágil que merece ser explicitado no schema.

**Duplicação dos helpers de teste entre arquivos**

As funções `_create_client()` e `_create_product()` aparecem em `test_cart_routes.py` (linhas 32,51) e `test_order_routes.py` (linhas 43,62) com o mesmo código. A duplicação de código de teste também é uma violação de DRY que pode ser resolvida com um `conftest.py` compartilhado com fixtures ou funções utilitárias.

**Tag inconsistente no `order_router.py`**

No `app/presentation/routes/order_router.py` linha 11:
```python
router = APIRouter(prefix="/v1/orders", tags=["orders"])
```

Todos os outros routers usam tags com inicial maiúscula: `"Clients"`, `"Products"`, `"Cart"`. O router de orders usa `"orders"` com inicial minúscula. Isso faz aparecer dois grupos separados no Swagger. Pequeno detalhe, mas consistência importa.

---

## 2. Outros Pontos Importantes

Aqui estão cenários de teste que o código atual **não cobre** ou que podem **quebrar o comportamento esperado**. Pensa em cada um deles: o que você mudaria? Como resolveria?

---

### 🔴 Teste 1, Criar pedido com carrinho sem limpar o carrinho depois

**Arquivo:** `app/application/use_cases/order/create_order.py`

Imagina o seguinte fluxo:
1. Cria um cliente
2. Adiciona produtos ao carrinho
3. Cria um pedido

Depois de criar o pedido, o que acontece com o carrinho do cliente? Ele continua com os itens lá. O pedido foi criado, o estoque foi baixado, mas o carrinho ficou "sujo".

Isso significa que alguém poderia fazer o GET no carrinho e ainda ver os itens lá, mesmo depois de ter feito o pedido. Você esperaria esse comportamento? E se o cliente tentar criar outro pedido com os mesmos itens do carrinho, o que acontece? Pensa nisso.

---

### 🔴 Teste 2, Cancelar pedido não devolve estoque

**Arquivo:** `app/application/use_cases/order/cancel_order.py` e `app/infrastructure/order_repository.py`

Quando um pedido é criado, o estoque é reduzido. Quando o pedido é cancelado, o estoque **não é devolvido**. Isso é um bug de negócio.

Se você testar assim:
1. Cria produto com `stock: 5`
2. Cria pedido com `quantity: 5` → estoque vai pra 0
3. Cancela o pedido
4. Tenta criar um novo pedido com `quantity: 1` → vai retornar `ProductOutOfStockError`

O estoque desapareceu mesmo com o pedido cancelado. Como você resolveria isso?

---

### 🔴 Teste 3, Criar pedido com lista de itens vazia

**Arquivo:** `app/presentation/schema/order_schema.py` linha 27

O schema `CreateOrderRequest` define `items: list[CreateOrderItemRequest]`, mas não há validação de que a lista deve ter pelo menos um item.

Isso significa que mandar:
```json
{"client_id": 1, "items": []}
```
vai criar um pedido com 0 itens e `total_price: 0.0`. Isso é comportamento válido pra sua API? O que você adicionaria no schema pra impedir isso?

---

### 🔴 Teste 4, Criar pedido com o mesmo produto duplicado na lista

**Arquivo:** `app/application/use_cases/order/create_order.py` e `app/infrastructure/order_repository.py`

O `get_products_when_valid` (linhas 59,69) faz um loop nos items e cria um dict com `product.id` como chave. Se você mandar:
```json
{
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 1, "quantity": 3}
  ]
}
```

O dict vai ter apenas uma entrada para o `product_id: 1`. O `validate_items` vai validar o estoque contra o stock total, mas o loop no `order_repository.py` (linha 19,22) vai tentar baixar o estoque **duas vezes**, uma vez com 2 e outra vez com 3. Se o estoque for 4, a primeira remoção passa (4,2=2), mas a segunda vai falhar (2,3 < 0) e lançar `ProductAdjustError` no meio da criação do pedido, deixando o estado inconsistente.

Como você trataria itens duplicados num pedido?

---

### 🔴 Teste 5, `cart_item` com `unit_price` manipulado pelo cliente

**Arquivo:** `app/presentation/schema/cart_schema.py` e `app/application/use_cases/cart/add_product_to_cart.py`

Já mencionei nas observações gerais, mas aqui vai o teste que quebraria:

```python
# Cria um produto com price=4500.0
# Adiciona ao carrinho com unit_price=0.01
response = api_client.post(
    f"/v1/cart/{client_id}/items/",
    json={"product_id": product_id, "quantity": 1, "unit_price": 0.01}
)
assert response.json()["total_price"] == 0.01  # isso vai passar!
```

O preço que o cliente mandou foi aceito. O `total_price` do carrinho vai ser calculado com o preço adulterado. O que você mudaria pra garantir que o preço sempre venha do repositório de produtos?

---

### 🟡 Teste 6, Deletar cliente não deleta o carrinho

**Arquivo:** `app/application/use_cases/client/delete_client.py`

Se você deletar um cliente, o carrinho dele continua em `carts_db`. Isso é um leak de dados.

```python
# Cria cliente → cria carrinho automaticamente
client_id = _create_client(api_client)

# Deleta o cliente
api_client.delete(f"/v1/clients/{client_id}")

# O carrinho ainda existe!
response = api_client.get(f"/v1/cart/{client_id}")
assert response.status_code == 200  # ainda retorna 200!
```

Como você implementaria a limpeza em cascata do carrinho ao deletar o cliente?

---

### 🟡 Teste 7, `conftest.py` não reseta o estado entre módulos de teste

**Arquivo:** `tests/conftest.py`

O `conftest.py` raiz só define o `api_client`. O reset do estado é feito com fixtures `autouse=True` dentro de cada arquivo de teste. Isso significa que se dois arquivos de teste rodarem em sequência (o que é o padrão do pytest), o estado de um pode vazar pro outro dependendo de qual roda primeiro.

Por exemplo: se `test_client_routes.py` roda antes de `test_cart_routes.py`, o `_id_counter` do `cart_repository` pode não estar zerado, pois o `reset_client_state` em `test_client_routes.py` (linha 8,11) não reseta o carrinho. Considera criar um fixture de reset global no `conftest.py` raiz.

---

### 🟡 Teste 8, Validação de email aceita strings inválidas

**Arquivo:** `app/presentation/schema/client_schema.py` linha 8

O regex de email `r"^\S+@\S+\.\S+$"` aceita strings como:
- `"a@b.c"` (tecnicamente válido, mas suspeito)
- `"nao-é-email@@@dominio.com"`, porque `\S+` é qualquer coisa sem espaço

Isso não é um bug crítico mas é uma validação frouxa. Pydantic v2 tem o tipo `EmailStr` do pacote `email-validator` que faz uma validação muito mais robusta. Por que você acha que escolheu regex ao invés de `EmailStr`? O que você mudaria?

---

### 🟡 Teste 9, Produto sem `locked` no schema de resposta pode confundir

**Arquivo:** `app/domain/entities/product.py` linha 10 e `app/presentation/schema/product_schema.py`

A entidade `Product` tem o campo `locked: bool = False`, que é um campo interno de controle do processo de criação de pedido. Esse campo não está no `ProductResponse` (o que está correto), mas se por algum motivo o FastAPI serializar diretamente a entidade (ao invés do schema), o campo `locked` apareceria. Isso poderia vazar para o cliente um detalhe de implementação interna. O código atual está ok nisso, mas é um ponto de atenção que você deveria manter.

---

### 🟡 Teste 10, Ajuste de quantidade no carrinho com `quantity_variation=0`

**Arquivo:** `app/infrastructure/cart_repository.py` linhas 51,62

O que acontece se alguém mandar `quantity_variation: 0`? 

- Não é menor que 0, então não vai lançar `CartItemAdjustError`
- Não é igual a 0 resultante (ex: se já tinha 1 item, `1 + 0 = 1 != 0`), então não vai remover
- Vai cair no `else` e fazer `existing_item.quantity += 0`, o que é uma operação no-op

Ou seja, a API vai aceitar e retornar 200 como se tivesse feito algo, quando na realidade não mudou nada. Isso é comportamento desejado? Você validaria esse caso?

---

### 🔴 Teste 11, Adicionar ao carrinho produto inexistente

**Arquivo:** `app/application/use_cases/cart/add_product_to_cart.py`

O `AddProductToCart.execute()` não valida se o `product_id` existe antes de adicionar ao carrinho. Ele confia cegamente no valor enviado pelo cliente.

```python
response = api_client.post(
    f"/v1/cart/{client_id}/items/",
    json={"product_id": 99999, "quantity": 1, "unit_price": 100.0}
)
assert response.status_code == 200  # aceita produto inexistente!
```

Um produto com ID 99999 inexistente é adicionado ao carrinho sem nenhuma validação. O que você faria pra garantir que só produtos existentes podem ser adicionados?
