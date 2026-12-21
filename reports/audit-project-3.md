================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy, flask-cors, marshmallow, requests, python-dotenv
Domain:        Task Manager API (usuários, tarefas, categorias, relatórios)
Architecture:  Organização parcial — models/routes/services/utils, mas regra presa nas rotas
Source files:  13 files analyzed
DB tables:     users, tasks, categories
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask
Files:   13 analyzed | ~1.100 lines of code

## Summary
CRITICAL: 3 | HIGH: 4 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] Senha com MD5 e hash exposto nas respostas
File: models/user.py:16-32; routes/user_routes.py:33, 85-86, 129, 207-211
Description: Senhas com MD5 sem salt e to_dict() incluindo o campo password, devolvido em detalhe, criação, atualização e login.
Impact: Hash rápido e sem salt é quebrável em massa; a API entrega o material para o ataque.
Recommendation: Hash com Werkzeug e serialização sem password em nenhuma resposta.

### [CRITICAL] Credenciais hardcoded
File: app.py:11-13; services/notification_service.py:7-10
Description: SECRET_KEY fixa no código e usuário/senha SMTP fixos no service de notificação.
Impact: Segredos no repositório, rotação exige deploy e contas expostas.
Recommendation: Configuração por variáveis de ambiente (config/settings.py); notificação sem credenciais no código.

### [CRITICAL] Token de login falso
File: routes/user_routes.py:185-211
Description: O login devolve "fake-jwt-token-<id>" e nenhum endpoint verifica autenticação/autorização.
Impact: Qualquer pessoa acessa e altera dados de qualquer usuário, inclusive deletar.
Recommendation: Emitir JWT assinado no login (segredo por ambiente) e proteger as rotas com middleware de autenticação e autorização por papel.

### [HIGH] APIs deprecated
File: models/user.py:14, 29-32; models/task.py:15-16, 52; routes/task_routes.py:31, 42, 51, 67, 72, 117, 122, 158, 188, 195, 215, 227, 285; routes/user_routes.py:29, 94, 136, 155, 172; routes/report_routes.py:35, 42, 45, 71, 105, 133, 192, 213; seed.py:66-74
Description: datetime.utcnow() (deprecated no Python 3.12) espalhado por models, rotas e seed; Query.get() (legado no SQLAlchemy 2.0) em todas as rotas; MD5 para senha.
Impact: Warnings hoje, quebra em versões futuras e comportamento de timezone ambíguo.
Recommendation: datetime.now(timezone.utc), db.session.get(Model, id) e hash de senha moderno.

### [HIGH] Regra de negócio presa nas rotas
File: routes/user_routes.py:42-211; routes/task_routes.py:11-299; routes/report_routes.py:12-223
Description: As rotas validam, decidem regra, acessam o banco, montam relatórios e formatam resposta; não há camada de controllers.
Impact: Regra acoplada ao HTTP, duplicada entre endpoints e difícil de testar.
Recommendation: Controllers por domínio concentrando o fluxo; rotas (views) só traduzindo HTTP.

### [HIGH] Queries N+1 e carregamento total em memória
File: routes/user_routes.py:10-25; routes/task_routes.py:11-63, 273-299; routes/report_routes.py:12-102
Description: Listagens acessam relacionamentos item a item (len(u.tasks), user/category por tarefa) e estatísticas/relatórios carregam todas as tarefas para contar em Python.
Impact: Performance degrada linearmente com a base em endpoints de leitura frequentes.
Recommendation: Eager loading (joinedload) e agregações no banco (COUNT/GROUP BY) onde o cálculo é simples.

### [HIGH] Debug ligado e CORS aberto
File: app.py:15, 33-34
Description: app.run(debug=True, host="0.0.0.0") e CORS sem restrição de origem.
Impact: Depurador e superfície de ataque expostos se subir assim fora de desenvolvimento.
Recommendation: Debug/porta/host e CORS configuráveis por ambiente, seguros por padrão.

### [MEDIUM] Validação duplicada e inconsistente
File: routes/user_routes.py:61-72, 105-122; routes/task_routes.py:85-155, 156-224; utils/helpers.py:19-23, 57-108
Description: Regex de e-mail, papéis e limites repetidos nas rotas, apesar de helpers já existirem; parte da validação usa helpers e parte não.
Impact: Regras divergem entre criar e atualizar.
Recommendation: Validadores únicos nos controllers, reutilizando os helpers.

### [MEDIUM] Tratamento de erro frágil
File: routes/user_routes.py:130-132, 149-151; routes/task_routes.py:62-64, 137-139, 204-206, 236-238; routes/report_routes.py:186-188, 207-209, 221-223; utils/helpers.py:43-50, 88-89
Description: except: nu em vários pontos, mensagens genéricas sem log e print como mecanismo de log.
Impact: Erros reais são engolidos e difíceis de diagnosticar.
Recommendation: Error handler centralizado, exceções específicas e logging.

### [MEDIUM] Dependências declaradas e não usadas
File: requirements.txt:1-6
Description: marshmallow, requests e python-dotenv declarados sem uso no código.
Impact: Superfície de ataque e tempo de instalação maiores sem benefício.
Recommendation: Remover dependências não usadas; manter só o que o código importa.

### [MEDIUM] Notificação síncrona acoplada e com estado em memória
File: services/notification_service.py:4-48
Description: Service guarda notificações em lista em memória (some no restart), envia e-mail síncrono no fluxo e imprime erros.
Impact: Perda de histórico, latência no request e comportamento diferente entre instâncias.
Recommendation: Configuração por ambiente, envio tolerante a falha e registro explícito do limite em memória.

### [LOW] Magic numbers e constantes duplicadas
File: models/task.py:12, 39-48; utils/helpers.py:110-116; routes/user_routes.py:64-65, 71, 115, 121
Description: Prioridade padrão, status/papéis válidos e tamanho mínimo de senha repetidos como literais, mesmo com constantes definidas em helpers.
Impact: Ajustar uma regra exige caçar ocorrências.
Recommendation: Constantes nomeadas únicas importadas por models e controllers.

### [LOW] Imports não usados e código morto
File: app.py:7; models/task.py:3; routes/user_routes.py:6; utils/helpers.py:3-7
Description: os/sys/json, json, hashlib/json e vários imports sem uso.
Impact: Ruído e falsa impressão de dependências.
Recommendation: Remover imports mortos.

### [LOW] Serialização manual repetida
File: models/user.py:16-25; models/task.py:23-36; models/category.py:13-21; routes/user_routes.py:14-24, 160-181; routes/task_routes.py:24-61
Description: to_dict() existe nos models, mas as rotas remontam dicts manualmente com campos diferentes.
Impact: Respostas inconsistentes entre endpoints do mesmo recurso.
Recommendation: Serialização única no model, reutilizada pelos controllers.

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y

## Resolução na Fase 3 (cruzamento CRITICAL/HIGH)

Todos os findings CRITICAL e HIGH acima foram corrigidos no código final,
nenhum encerrado só com justificativa: hash Werkzeug sem exposição,
credenciais por ambiente, login emitindo JWT assinado (sem token 401,
token forjado/adulterado 401, papel insuficiente 403, token válido 200),
APIs deprecated substituídas, controllers por domínio, eager
loading/agregações e debug/CORS por ambiente.
