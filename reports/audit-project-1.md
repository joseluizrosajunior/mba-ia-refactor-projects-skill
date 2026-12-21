================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 5 | HIGH: 3 | MEDIUM: 4 | LOW: 2

## Findings

### [CRITICAL] SQL Injection
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155-166, 174, 188, 192, 220, 224, 279-281, 289-299
Description: Todas as queries são montadas por concatenação de strings com valores vindos do cliente, incluindo login (email/senha), busca com LIKE e criação de produto/usuário/pedido.
Impact: Um atacante pode extrair, alterar ou apagar dados do banco, inclusive contornar o login.
Recommendation: Queries parametrizadas com placeholders em todas as consultas.

### [CRITICAL] Endpoint de SQL arbitrário e reset sem autenticação
File: app.py:47-78
Description: POST /admin/query executa qualquer SQL enviado no corpo da requisição e POST /admin/reset-db apaga todas as tabelas, ambos sem autenticação.
Impact: Controle total do banco por qualquer pessoa que alcance a API.
Recommendation: Remover os dois endpoints; reset vira script local fora da API.

### [CRITICAL] Credenciais hardcoded e segredo exposto
File: app.py:7-8, controllers.py:289, database.py:75-79
Description: SECRET_KEY fixa no código, DEBUG ligado, health check devolvendo a própria secret_key e usuários seed com senhas conhecidas.
Impact: Sessões forjáveis, informações internas expostas e contas padrão acessíveis.
Recommendation: Configuração por variáveis de ambiente, debug desligado por padrão, health check sem segredos e seed com senhas via hash.

### [CRITICAL] Senhas em texto puro e expostas nas respostas
File: models.py:83, 99, 105-120, 122-131; database.py:31, 75-79
Description: Senhas gravadas e comparadas em texto puro e incluídas nas respostas de listagem/detalhe de usuários.
Impact: Vazamento do banco ou de uma listagem expõe todas as senhas reutilizáveis.
Recommendation: Hash de senha com Werkzeug, login por verificação de hash e serialização sem o campo senha.

### [CRITICAL] God File
File: models.py:1-314, controllers.py:1-292
Description: models.py concentra produtos, usuários, pedidos, relatórios, SQL, validação de estoque e formatação; controllers.py concentra todos os handlers, validações e notificações.
Impact: Impossível testar em isolamento; qualquer mudança afeta todos os domínios.
Recommendation: Separar models e controllers por domínio, views só com roteamento.

### [HIGH] Regra de negócio e notificação dentro dos controllers
File: controllers.py:188-220, 237-255
Description: Criação de pedido e mudança de status disparam e-mail/SMS/push via print dentro do handler, junto com validação e resposta HTTP.
Impact: Fluxo acoplado ao HTTP, difícil de testar e de evoluir as notificações.
Recommendation: Controller concentra o fluxo chamando models; notificação vira service (ou log) fora do handler.

### [HIGH] Estado global mutável
File: database.py:4-10
Description: Conexão SQLite global única, compartilhada entre threads com check_same_thread=False e nunca fechada.
Impact: Concorrência insegura, vazamento de conexão e testes que interferem entre si.
Recommendation: Conexão por contexto de requisição (Flask g + teardown), caminho do banco configurável.

### [HIGH] Validação presa e repetida nos handlers
File: controllers.py:24-62, 64-96, 146-165, 188-201
Description: Validação de produto duplicada em criar/atualizar; validações de usuário e pedido espalhadas nos handlers.
Impact: Regras divergem com o tempo e cada novo endpoint copia o mesmo bloco.
Recommendation: Validadores únicos e reutilizáveis chamados pelos controllers.

### [MEDIUM] Queries N+1
File: models.py:171-201, 203-233
Description: Listar pedidos consulta itens pedido a pedido e o nome do produto item a item.
Impact: Número de queries cresce com pedidos × itens; listagens ficam lentas.
Recommendation: Uma query com JOIN e agrupamento em memória.

### [MEDIUM] Duplicação de código
File: models.py:4-22, 24-41, 285-314; models.py:171-233
Description: Montagem do dict de produto repetida em três funções; listagem de pedidos do usuário e de todos os pedidos quase idênticas.
Impact: Correções precisam ser aplicadas em vários lugares.
Recommendation: Serializador e consulta de pedidos únicos e reutilizados.

### [MEDIUM] Tratamento de erro inconsistente e vazamento de detalhes
File: controllers.py:10-12, 21-22, 60-62, 95-96, 125-126, 292; app.py:77-78
Description: Todo handler captura Exception e devolve str(e) ao cliente; print é o mecanismo de log.
Impact: Detalhes internos vazam e o formato de erro não é confiável para clientes.
Recommendation: Error handler centralizado, log via logging e respostas padronizadas.

### [MEDIUM] CORS aberto e debug em produção
File: app.py:8-9, 88
Description: CORS liberado para qualquer origem e servidor com debug=True em 0.0.0.0.
Impact: Superfície de ataque maior e depurador interativo exposto se for para produção assim.
Recommendation: Debug e CORS configuráveis por ambiente, desligados/restritos por padrão.

### [LOW] Magic numbers e strings mágicas
File: models.py:256-262; controllers.py:47-54, 242
Description: Faixas de desconto (1000/5000/10000, 2%/5%/10%), limites de nome e status/categorias como literais soltos.
Impact: Regras escondidas no código, difíceis de ajustar e auditar.
Recommendation: Constantes nomeadas de domínio/config.

### [LOW] Nomenclatura e código morto
File: models.py:2; controllers.py:8, 57, 106, 161, 179-183, 208-210
Description: Import sqlite3 não usado em models.py e prints de depuração espalhados pelos handlers.
Impact: Ruído na leitura e logs sem controle.
Recommendation: Remover import morto e trocar prints por logging.

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y

## Resolução na Fase 3 (cruzamento CRITICAL/HIGH)

Todos os findings CRITICAL e HIGH acima foram corrigidos no código final,
nenhum encerrado só com justificativa: queries parametrizadas, endpoints
admin perigosos removidos, configuração por ambiente com health sem
segredo, hash Werkzeug sem exposição, models/controllers por domínio,
notificação fora do handler, conexão por requisição, validação única e
login emitindo JWT assinado com rotas sensíveis protegidas (401/403).
