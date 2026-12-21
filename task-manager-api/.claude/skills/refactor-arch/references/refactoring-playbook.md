# Playbook de Refatoração — Transformações Antes/Depois

Uma transformação para cada anti-pattern do catálogo. Adapte a sintaxe à
stack detectada; a ideia é a mesma em qualquer linguagem.

## 1. SQL Injection → queries parametrizadas

Antes (Python):

```python
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "'")
```

Depois:

```python
cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
```

Busca com filtros opcionais: monte a cláusula com placeholders e acumule os
parâmetros numa lista — nunca interpolar valores na string da query.

## 2. Segredos hardcoded → configuração por ambiente

Antes:

```python
app.config["SECRET_KEY"] = "segredo-fixo-no-codigo"
```

```js
const config = { dbPass: "segredo-fixo-no-codigo", port: 3000 };
```

Depois (`config/settings.py` / `config/index.js`):

```python
import os
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
```

```js
const config = {
  dbPass: process.env.DB_PASS || "",
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
  port: Number(process.env.PORT) || 3000,
};
```

## 3. God File → models/controllers por domínio

Antes: `models.py` com produtos, usuários, pedidos e relatórios; ou
`AppManager.js` com banco, rotas, pagamento e relatório.

Depois:

```
src/models/produto_model.py     src/controllers/produto_controller.py
src/models/usuario_model.py     src/controllers/usuario_controller.py
src/models/pedido_model.py      src/controllers/pedido_controller.py
src/views/routes.py             src/middlewares/error_handler.py
```

Cada função migra para o arquivo do seu domínio e da sua camada, sem mudar
assinatura nem comportamento.

## 4. Senha em texto puro / hash fraco → hash de senha

Antes:

```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
cursor.execute("... WHERE email = ? AND senha = ?", (email, senha))
```

Depois (Werkzeug):

```python
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
# login: busca por email e confere com check_password_hash(user.password, senha)
```

Node (crypto nativo):

```js
const crypto = require('crypto');
const hash = crypto.scryptSync(pwd, crypto.randomBytes(16).toString('hex'), 64);
```

E a serialização do usuário nunca inclui `password`/`senha`.

## 5. Endpoint destrutivo sem autenticação → remoção

Antes: `POST /admin/reset-db` apagando tabelas e `POST /admin/query`
executando SQL do cliente, sem autenticação.

Depois: endpoints removidos. Reset de banco, se necessário, vira script
local fora da API; consulta arbitrária não existe em API pública.

## 6. Regra presa na rota → controller + view fina

Antes (rota valida, calcula, notifica e responde):

```python
@app.route("/pedidos", methods=["POST"])
def criar_pedido():
    dados = request.get_json()
    # validação, cálculo de total, estoque, e-mail, SMS, push...
    return jsonify({...}), 201
```

Depois:

```python
# views/routes.py — só HTTP
@bp.route("/pedidos", methods=["POST"])
def criar_pedido():
    resultado, status = pedido_controller.criar(request.get_json(silent=True))
    return jsonify(resultado), status

# controllers/pedido_controller.py — fluxo e regra
def criar(dados):
    erro = validar_pedido(dados)
    if erro:
        return {"erro": erro}, 400
    ...
```

## 7. Estado global mutável → estado encapsulado

Antes:

```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection
```

Depois: conexão por contexto/requisição (Flask `g` + teardown) ou objeto de
banco injetado na composição do app; cache global vira cache com TTL ou é
removido se não tiver função real.

## 8. Callback hell → async/await

Antes:

```js
db.get(sql1, (err, course) => {
  db.get(sql2, (err, user) => {
    db.run(sql3, function (err) {
      db.run(sql4, function (err) { /* ... */ });
    });
  });
});
```

Depois:

```js
async function checkout(req, res, next) {
  try {
    const course = await courseModel.findActiveById(cursoId);
    if (!course) return res.status(404).send("Curso não encontrado");
    const user = await userModel.findOrCreate(...);
    const enrollment = await enrollmentModel.create(user.id, course.id);
    res.status(200).json({ msg: "Sucesso", enrollment_id: enrollment.id });
  } catch (err) { next(err); }
}
```

## 9. APIs deprecated → equivalentes modernos

Antes → Depois:

```python
datetime.utcnow()              # → datetime.now(timezone.utc)
User.query.get(user_id)        # → db.session.get(User, user_id)
hashlib.md5(pwd.encode())      # → generate_password_hash(pwd)
```

```js
new Buffer(pwd)                // → Buffer.from(pwd)
const bodyParser = require('body-parser'); app.use(bodyParser.json());
                               // → app.use(express.json())
```

## 10. N+1 → JOIN único

Antes: listar pedidos e, para cada um, consultar itens e, para cada item,
consultar o produto.

Depois:

```sql
SELECT p.*, i.produto_id, i.quantidade, i.preco_unitario, pr.nome AS produto_nome
FROM pedidos p
LEFT JOIN itens_pedido i ON i.pedido_id = p.id
LEFT JOIN produtos pr ON pr.id = i.produto_id
ORDER BY p.id
```

Agrupe as linhas por pedido em memória. Com ORM, use eager loading
(`joinedload`/`selectinload`) equivalente.

## 11. Validação duplicada → validador único

Antes: criar e atualizar repetem "nome obrigatório", "preço não pode ser
negativo", lista de categorias etc.

Depois: uma função `validar_produto(dados)` no controller, chamada pelos
dois fluxos, retornando a mensagem de erro ou `None`.

## 12. Erro vazando detalhe → error handler centralizado

Antes:

```python
except Exception as e:
    return jsonify({"erro": str(e)}), 500
```

Depois:

```python
# middlewares/error_handler.py
@app.errorhandler(Exception)
def handle_error(e):
    app.logger.exception(e)
    return jsonify({"erro": "Erro interno"}), 500
```

Em Express, middleware final `(err, req, res, next)` com o mesmo papel.
`print` de depuração vira `logging`/`console` apenas onde for log de verdade.


## 13. Token falso / endpoint aberto → autenticação e autorização reais

Antes:

```python
# login devolve token previsível; nenhum endpoint verifica acesso
return {"token": f"fake-jwt-token-{user.id}"}, 200

@bp.route("/admin/financial-report")
def financial_report():
    return jsonify(relatorio())  # aberto para qualquer pessoa
```

Depois:

```python
# middlewares/auth.py — JWT HS256, segredo por ambiente (JWT_SECRET)
def issue_token(user_id, role): ...   # assina sub/role/iat/exp
def verify_token(token): ...          # confere assinatura e expiração
def require_auth(view): ...           # 401 sem token válido
def require_role(*roles): ...         # 401 sem token, 403 sem papel

# login emite token assinado; rota administrativa exige papel
return {"token": issue_token(user.id, user.role)}, 200

@bp.route("/admin/financial-report")
@require_role("admin")
def financial_report():
    return jsonify(relatorio())
```

Em Express, o mesmo desenho com `crypto.createHmac`: service de auth
(emitir/verificar), middleware `requireAuth`/`requireRole` nas rotas
sensíveis e login verificando a senha com hash antes de emitir o token.
Validação obrigatória: sem token → 401, token forjado → 401, papel
insuficiente → 403, login válido → token aceito. Finding CRITICAL/HIGH
de autenticação nunca é encerrado só com justificativa.
