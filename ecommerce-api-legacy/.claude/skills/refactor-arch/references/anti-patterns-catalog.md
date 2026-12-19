# Catálogo de Anti-Patterns

Cruze o código contra cada item abaixo. Para cada ocorrência, registre
severidade, arquivo e linhas exatos, descrição, impacto e recomendação.

Escala de severidade:

- **CRITICAL** — falha grave de arquitetura ou segurança: expõe dados
  sensíveis, permite injeção, ou viola completamente a separação de
  responsabilidades.
- **HIGH** — forte violação de MVC/SOLID que dificulta muito manutenção e
  testes.
- **MEDIUM** — padronização, duplicação ou gargalo moderado de performance.
- **LOW** — legibilidade, nomenclatura, magic numbers.

---

## 1. SQL Injection — CRITICAL

Sinais de detecção:

- Query montada por concatenação/interpolação de variáveis:
  `"SELECT ... WHERE id = " + str(id)`, f-strings em SQL,
  `` `SELECT ... ${id}` ``, `query += " AND nome LIKE '%" + termo + "%'"`.
- Endpoint que executa SQL recebido do cliente (`request.json["sql"]`).

Recomendação: queries parametrizadas (placeholders `?`/`%s`/bind params) em
todas as consultas; remover qualquer endpoint de SQL arbitrário.

## 2. Credenciais e segredos hardcoded — CRITICAL

Sinais de detecção:

- `SECRET_KEY = "..."`, `dbPass: "..."`, `paymentGatewayKey: "pk_live_..."`,
  senhas de SMTP/banco em constantes no código-fonte.
- Segredo exposto em resposta de API (ex.: health check retornando a chave).

Recomendação: ler de variáveis de ambiente via módulo de config; rotacionar
os valores que já estiveram no código; nunca devolver segredo em resposta.

## 3. God Class / God File — CRITICAL

Sinais de detecção:

- Um arquivo/classe concentrando rotas, regra de negócio, SQL, validação e
  formatação de vários domínios (centenas de linhas, ex.: `models.py` com
  produtos, usuários, pedidos e relatórios; `AppManager` com banco, rotas,
  pagamento e relatório).

Recomendação: separar por domínio e por camada (models, controllers,
views/routes), um arquivo por responsabilidade.

## 4. Senhas em texto puro ou hash fraco — CRITICAL

Sinais de detecção:

- Senha gravada/comparada em texto puro (`senha = '...'`, seed com
  senhas de seed conhecidas), retornada em listagens (`"senha": row["senha"]`).
- Hash caseiro ou rápido demais: MD5/SHA1 para senha, base64 repetido,
  truncamento de hash.

Recomendação: hash de senha com algoritmo próprio (Werkzeug
`generate_password_hash`, bcrypt, scrypt/argon2), salt automático; nunca
incluir senha/hash em respostas da API.

## 5. Endpoint administrativo destrutivo sem autenticação — CRITICAL

Sinais de detecção:

- Rotas como `/admin/reset-db`, `/admin/query`, `DELETE` sem qualquer
  verificação de identidade/autorização que apagam ou expõem dados.

Recomendação: remover endpoints de depuração; operações administrativas
exigem autenticação e autorização, fora do caminho público da API.

## 6. Regra de negócio presa em controllers/rotas — HIGH

Sinais de detecção:

- Validação, cálculo, notificação e decisão de fluxo dentro do handler da
  rota (ex.: controller que valida, calcula desconto, envia e-mail/SMS/push
  e monta a resposta).
- Rotas (views) acessando o banco diretamente e decidindo regra de negócio.

Recomendação: controllers concentram o fluxo chamando models/services;
views/routes só traduzem HTTP ↔ controller.

## 7. Estado global mutável — HIGH

Sinais de detecção:

- Conexão de banco global compartilhada (`db_connection = None` + `global`),
  cache global sem expiração (`let globalCache = {}`), contadores globais
  (`totalRevenue`) lidos/escritos por vários módulos.

Recomendação: encapsular estado em objetos com ciclo de vida claro
(conexão por requisição/contexto, cache com TTL, estado no banco).

## 8. Callback hell / fluxo assíncrono aninhado — HIGH

Sinais de detecção:

- Callbacks dentro de callbacks (3+ níveis) com contadores manuais de
  conclusão (`pending--`, `if (pending === 0) res.json(...)`).

Recomendação: `async/await` com funções pequenas por etapa; erros tratados
em um único lugar (middleware de erro).

## 9. APIs deprecated — HIGH

Sinais de detecção (identifique o uso e recomende o equivalente moderno):

| Deprecated | Equivalente moderno |
|---|---|
| `datetime.utcnow()` (Python 3.12+) | `datetime.now(timezone.utc)` |
| `Query.get(id)` (SQLAlchemy 2.0) | `db.session.get(Model, id)` |
| `hashlib.md5` para senha | `werkzeug.security.generate_password_hash` / bcrypt |
| `new Buffer(...)` (Node) | `Buffer.from(...)` |
| `body-parser` como pacote separado no Express 4.16+ | `express.json()` embutido |
| `request` (npm, arquivado) | `fetch` nativo / `axios` |
| `flask.escape`, `flask.Markup` | `markupsafe.escape`, `markupsafe.Markup` |

Recomendação: substituir pela API moderna equivalente, sem mudar o
comportamento observável.

## 10. Queries N+1 — MEDIUM

Sinais de detecção:

- Query dentro de loop sobre resultados de outra query (buscar itens de cada
  pedido, depois o nome de cada produto, um a um; relatório que consulta
  matrículas e pagamentos curso a curso).

Recomendação: uma query com `JOIN` (ou eager loading do ORM) e agrupamento
em memória.

## 11. Validação ausente ou duplicada — MEDIUM

Sinais de detecção:

- Handler que usa `request.get_json()`/`req.body` sem validar presença,
  tipo ou faixa; mesma validação copiada em criar/atualizar.
- Nomes de campos crípticos no payload sem documentação (`usr`, `eml`,
  `c_id`) — manter compatibilidade, mas validar e documentar.

Recomendação: validação única e reutilizável na borda (controller), com
mensagens de erro consistentes.

## 12. Tratamento de erro inconsistente / vazamento de detalhes — MEDIUM

Sinais de detecção:

- `except:` nu, `except Exception as e: return {"erro": str(e)}` expondo
  erro interno ao cliente, `print` como mecanismo de log, respostas de erro
  ora texto puro ora JSON sem padrão.

Recomendação: middleware/error handler centralizado, log estruturado,
respostas de erro padronizadas sem detalhes internos.

## 13. Duplicação de código — MEDIUM

Sinais de detecção:

- Blocos quase idênticos repetidos (montar dict de produto em 3 funções,
  listar pedidos do usuário vs. todos os pedidos, validar usuário em
  criar/atualizar).

Recomendação: extrair função/método único (serializador, validador, consulta)
e reutilizar.

## 14. Magic numbers e strings mágicas — LOW

Sinais de detecção:

- Limiares e taxas soltos (`> 10000`, `* 0.1`, `len(nome) > 200`, status
  como strings repetidas sem constante).

Recomendação: constantes nomeadas no módulo de config ou do domínio.

## 15. Nomenclatura e legibilidade — LOW

Sinais de detecção:

- Variáveis de uma letra fora de escopo trivial (`u`, `e`, `cc`, `cid`),
  funções que fazem mais do que o nome diz, imports não usados, código morto.

Recomendação: nomes que expressam intenção; remover imports/código mortos.
