# Skill de Auditoria e Refatoração Arquitetural — `refactor-arch`

Skill para Claude Code que analisa, audita e refatora um projeto legado para
o padrão MVC, independente de linguagem ou framework. Foi criada a partir da
análise manual de três projetos legados e executada nos três: dois
Python/Flask (um monolítico e um parcialmente organizado) e um
Node.js/Express.

## Análise Manual

### Projeto 1 — `code-smells-project/` (Python/Flask, API de e-commerce)

| Severidade | Problema | Por que importa |
|---|---|---|
| CRITICAL | SQL Injection em todas as queries de `models.py` (concatenação de strings, inclusive login e busca) | Extração/alteração de dados e contorno de login por qualquer cliente |
| CRITICAL | `POST /admin/query` executa SQL arbitrário e `POST /admin/reset-db` apaga as tabelas, sem autenticação | Controle total do banco por quem alcança a API |
| CRITICAL | `SECRET_KEY` hardcoded, debug ligado e health check devolvendo a própria chave | Sessões forjáveis e segredo exposto em endpoint público |
| CRITICAL | Senhas em texto puro, retornadas nas listagens de usuários | Vazamento expõe senhas reutilizáveis de todos os usuários |
| HIGH | God files: `models.py` e `controllers.py` concentram todos os domínios | Impossível testar em isolamento; qualquer mudança afeta tudo |
| HIGH | Conexão SQLite global compartilhada entre threads | Concorrência insegura e testes que interferem entre si |
| MEDIUM | N+1 ao listar pedidos (itens e produto um a um) | Queries crescem com pedidos × itens |
| MEDIUM | Validação de produto duplicada em criar/atualizar e erro vazando `str(e)` | Regras divergem e detalhes internos vazam |
| LOW | Magic numbers nas faixas de desconto e limites | Regras escondidas no código |
| LOW | Prints de depuração e import morto | Ruído e log sem controle |

### Projeto 2 — `ecommerce-api-legacy/` (Node.js/Express, LMS com checkout)

| Severidade | Problema | Por que importa |
|---|---|---|
| CRITICAL | Credenciais de banco e chave live de pagamento hardcoded em `utils.js` | Quem lê o repositório tem as credenciais de produção |
| CRITICAL | God Class `AppManager`: banco, rotas, pagamento, relatório e deleção numa classe só | Nenhuma parte testável em isolamento |
| CRITICAL | Número do cartão e chave do gateway impressos no log; hash de senha caseiro com base64 truncado | Dados de pagamento em log e senhas reversíveis |
| CRITICAL | `DELETE /api/users/:id` deixa matrículas/pagamentos órfãos; relatório financeiro sem autenticação | Banco inconsistente e dados financeiros públicos |
| HIGH | Callback hell com contadores manuais de conclusão | Fluxo frágil, erros engolidos, resposta duplicada/ausente |
| HIGH | Estado global mutável (`globalCache`, `totalRevenue`) | Estado imprevisível entre requisições |
| MEDIUM | N+1 no relatório financeiro (curso → matrículas → usuário/pagamento) | Relatório degrada com o crescimento da base |
| MEDIUM | Validação fraca e payload críptico (`usr`, `eml`, `c_id`, `card`) | Entrada inválida chega ao banco/pagamento |
| LOW | Variáveis de uma letra (`u`, `e`, `cc`, `cid`) | Leitura lenta e risco de troca de variável |
| LOW | Código morto (`totalRevenue` exportado sem uso) e regra de aprovação embutida no handler | Ruído e regra escondida |

### Projeto 3 — `task-manager-api/` (Python/Flask, organização parcial)

| Severidade | Problema | Por que importa |
|---|---|---|
| CRITICAL | Senha com MD5 sem salt e hash incluído nas respostas (`to_dict`) | Hash quebrável em massa, entregue pela própria API |
| CRITICAL | `SECRET_KEY` e credenciais SMTP hardcoded | Segredos no repositório |
| CRITICAL | Login devolve token falso e nenhum endpoint verifica autenticação | Qualquer pessoa altera dados de qualquer usuário |
| HIGH | APIs deprecated: `datetime.utcnow()`, `Query.get()`, MD5 para senha | Quebra em versões futuras e timezone ambíguo |
| HIGH | Regra de negócio presa nas rotas, sem camada de controllers | Regra acoplada ao HTTP e duplicada |
| HIGH | N+1 e estatísticas carregando tudo em memória | Leitura degrada linearmente com a base |
| MEDIUM | Validação duplicada apesar de existirem helpers | Regras divergem entre criar e atualizar |
| MEDIUM | `except:` nu, dependências declaradas e não usadas (marshmallow, requests, python-dotenv) | Erros engolidos e superfície de ataque maior |
| LOW | Constantes duplicadas como literais (status, papéis, limites) | Ajustar regra exige caçar ocorrências |
| LOW | Imports mortos e serialização manual repetida nas rotas | Ruído e respostas inconsistentes |

## Construção da Skill

A skill vive em `.claude/skills/refactor-arch/` dentro de cada projeto
(criada no Projeto 1 e copiada para os outros dois, sem alterações):

```
refactor-arch/
├── SKILL.md                              # orquestra as 3 fases
└── references/
    ├── project-analysis.md               # heurísticas de detecção de stack/arquitetura
    ├── anti-patterns-catalog.md          # 15 anti-patterns com severidade e sinais
    ├── audit-report-template.md          # formato do relatório da Fase 2
    ├── mvc-guidelines.md                 # regras do MVC alvo
    └── refactoring-playbook.md           # 12 transformações antes/depois
```

Decisões de design:

- **SKILL.md enxuto, conhecimento nas referências.** O SKILL.md só orquestra
  as fases e define os formatos de saída; o conhecimento de domínio fica nos
  cinco arquivos de referência, um por área exigida. Isso mantém o prompt
  principal curto e permite evoluir o catálogo sem tocar na orquestração.
- **Três fases com pausa obrigatória.** Fase 1 detecta stack e imprime o
  resumo; Fase 2 audita contra o catálogo, gera o relatório no template e
  **para pedindo confirmação**; Fase 3 só refatora após o "sim", preservando
  o contrato externo e validando boot + endpoints de verdade.
- **Catálogo com sinais de detecção concretos.** Cada anti-pattern traz
  exemplos do que procurar no código (concatenação em SQL, `except:` nu,
  query dentro de loop), não descrições vagas. São 15 itens cobrindo
  CRITICAL a LOW, incluindo um item próprio de **APIs deprecated** com tabela
  de equivalentes modernos (`datetime.utcnow()` → `datetime.now(timezone.utc)`,
  `Query.get()` → `db.session.get()`, MD5 → hash de senha, etc.).
- **Playbook espelhando o catálogo.** 12 transformações com antes/depois em
  Python e JavaScript, para a Fase 3 aplicar a correção correspondente a
  cada finding sem improvisar.
- **Agnóstica de tecnologia.** A detecção de stack é por evidência
  (manifestos de dependência, imports, entry point), os anti-patterns são
  descritos pelo padrão e não pela sintaxe de uma linguagem, e as guidelines
  de MVC definem responsabilidades por camada, não pastas de um framework.
  A prova é a execução nos três projetos sem alterar a skill.
- **Contrato externo preservado.** Endpoints, métodos, payloads e formatos
  de resposta são mantidos; a única exceção são endpoints cuja existência é
  o próprio problema de segurança (SQL arbitrário e reset sem autenticação
  do Projeto 1), removidos e registrados no relatório.

Desafios encontrados:

- **Projeto já parcialmente organizado (Projeto 3):** a skill precisou
  evoluir a estrutura existente (criar controllers e config) em vez de
  reescrever tudo, e detectar problemas de código mesmo com camadas
  presentes — o catálogo cobre os dois tipos.
- **Compatibilidade de payload (Projeto 2):** os campos crípticos do
  checkout (`usr`, `eml`, `c_id`, `card`) foram mantidos por contrato, com
  validação e documentação no controller.
- **Seed com senhas conhecidas:** mantidas como dado de demonstração, mas
  gravadas com hash; o login continua funcionando com as senhas do seed.

## Resultados

Relatórios completos da Fase 2 em `reports/audit-project-{1,2,3}.md`.

| Projeto | Stack detectada | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1 — code-smells-project | Python + Flask 3.1.1 | 5 | 3 | 4 | 2 | 14 |
| 2 — ecommerce-api-legacy | JavaScript + Express 4.18.2 | 4 | 3 | 3 | 2 | 12 |
| 3 — task-manager-api | Python + Flask 3.0.0 | 3 | 4 | 4 | 3 | 14 |

### Antes/depois da estrutura

Projeto 1 — de 4 arquivos monolíticos para MVC:

```
antes: app.py  controllers.py  models.py  database.py
depois:
├── app.py (composition root)
└── src/
    ├── config/settings.py
    ├── database.py
    ├── models/      produto_model.py  usuario_model.py  pedido_model.py
    ├── controllers/ produto_controller.py  usuario_controller.py  pedido_controller.py
    ├── views/routes.py
    └── middlewares/ error_handler.py  auth.py (JWT + autorização)
```

Projeto 2 — da God Class para MVC:

```
antes: src/app.js  src/AppManager.js  src/utils.js
depois:
└── src/
    ├── app.js (entry point)
    ├── config/index.js
    ├── models/      database.js  userModel.js  courseModel.js
    ├── controllers/ checkoutController.js
    ├── views/routes.js
    ├── middlewares/ errorHandler.js  auth.js (JWT + autorização)
    └── services/    password.js  auth.js
```

Projeto 3 — de camadas parciais para MVC completo:

```
antes: app.py  database.py  models/  routes/  services/  utils/  seed.py
depois:
├── app.py (composition root)   seed.py
└── src/
    ├── config/settings.py
    ├── database.py
    ├── models/      user.py  task.py  category.py
    ├── controllers/ user_controller.py  task_controller.py  report_controller.py
    ├── views/routes.py
    ├── middlewares/ error_handler.py  auth.py (JWT + autorização)
    ├── services/notification_service.py
    └── utils/helpers.py
```

Correções aplicadas nos três: configuração por variáveis de ambiente (sem
segredos no código), queries parametrizadas, hash de senha moderno
(Werkzeug/scrypt) sem expor senha/hash nas respostas, N+1 substituído por
JOIN/agregação, validação única, error handler centralizado, APIs
deprecated substituídas e estado global eliminado. No Projeto 1, os
endpoints `/admin/query` e `/admin/reset-db` foram removidos.

### Checklist de validação

**Projeto 1 — code-smells-project**

- [x] Fase 1: linguagem, framework, domínio e nº de arquivos corretos
- [x] Fase 2: relatório no template, arquivo/linhas exatos, ordenado por severidade, 14 findings (≥5, com CRITICAL), pausa para confirmação
- [x] Fase 3: MVC, config sem hardcoded, models, views/routes, controllers, error handling centralizado, entry point claro
- [x] Aplicação sobe sem erros e endpoints respondem — validação executada: **18/18 checagens** (health sem segredo, CRUD de produtos, busca, usuários sem senha, login com hash do seed, tentativa de SQL injection no login bloqueada com 401, pedido com total correto, listagens com JOIN, relatório de vendas, endpoints admin removidos com 404)

**Projeto 2 — ecommerce-api-legacy**

- [x] Fase 1: linguagem, framework, domínio e nº de arquivos corretos
- [x] Fase 2: relatório no template, arquivo/linhas exatos, ordenado por severidade, 12 findings (≥5, com CRITICAL), pausa para confirmação
- [x] Fase 3: MVC, config sem hardcoded, models, views/routes, controllers, error handling centralizado, entry point claro
- [x] Aplicação sobe sem erros e endpoints respondem — validação executada: **8/8 checagens** (relatório financeiro do seed, checkout aprovado, checkout recusado, bad request, curso inexistente, relatório após checkout, deleção de usuário em cascata sem órfãos)

**Projeto 3 — task-manager-api**

- [x] Fase 1: Python/Flask e domínio Task Manager detectados, nº de arquivos correto
- [x] Fase 2: relatório no template, arquivo/linhas exatos, ordenado por severidade, 14 findings (≥5, com CRITICAL), detecção de APIs deprecated incluída, pausa para confirmação
- [x] Fase 3: MVC, config sem hardcoded, models, views/routes, controllers, error handling centralizado, entry point claro
- [x] Aplicação sobe sem erros e endpoints respondem — validação executada: **21/21 checagens** (seed, usuários sem password, login com hash, CRUD de usuários/tasks/categorias, busca, estatísticas, relatórios, tarefas do usuário)

Observações: a mesma skill, sem nenhuma alteração, detectou as duas stacks
e encontrou problemas nos três níveis de organização. Finding CRITICAL ou
HIGH nunca é encerrado só com justificativa: autenticação/autorização
foram corrigidas nos três projetos — login emite JWT assinado (segredo
`JWT_SECRET` por ambiente), rotas sensíveis exigem token válido e rotas
administrativas exigem papel admin/manager. Validação de auth executada
nos três: sem token 401, token forjado/adulterado 401, papel insuficiente
403, token válido do login 200 (Projeto 1: 9/9, Projeto 2: 10/10,
Projeto 3: 11/11 checagens de autenticação/autorização e fluxos).

## Como Executar

Pré-requisito: Claude Code instalado e configurado.

Executar a skill em cada projeto:

```bash
cd code-smells-project
claude "/refactor-arch"

cd ../ecommerce-api-legacy
claude "/refactor-arch"

cd ../task-manager-api
claude "/refactor-arch"
```

A skill imprime a análise (Fase 1), o relatório de auditoria (Fase 2) e
pausa pedindo confirmação antes de refatorar (Fase 3).

Rodar as aplicações refatoradas:

```bash
# Projeto 1 — http://localhost:5000
cd code-smells-project
pip install -r requirements.txt
python app.py

# Projeto 2 — http://localhost:3000 (exemplos em api.http)
cd ecommerce-api-legacy
npm install
npm start

# Projeto 3 — http://localhost:5000
cd task-manager-api
pip install -r requirements.txt
python seed.py
python app.py
```

Configuração opcional por variáveis de ambiente: `SECRET_KEY`, `PORT`,
`HOST`, `FLASK_DEBUG`, `DATABASE_PATH`/`DATABASE_URL`, `CORS_ORIGINS` e, no
Projeto 3, `SMTP_HOST`/`SMTP_PORT`/`SMTP_USER`/`SMTP_PASSWORD`; no Projeto 2,
`PAYMENT_GATEWAY_KEY` e `DB_PATH`.

Para validar: suba cada aplicação e exercite os endpoints principais
(listagens, criação, login/checkout e relatórios), conferindo as respostas
descritas na seção Resultados.
