================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js)
Framework:     Express 4.18.2
Dependencies:  sqlite3
Domain:        LMS API com fluxo de checkout (cursos, matrículas, pagamentos)
Architecture:  God Class única — AppManager concentra banco, rotas, pagamento e relatório
Source files:  3 files analyzed
DB tables:     users, courses, enrollments, payments, audit_logs
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 3 | LOW: 2

## Findings

### [CRITICAL] Credenciais e chaves hardcoded
File: src/utils.js:1-7
Description: Usuário/senha de banco, chave live de gateway de pagamento e usuário SMTP fixos no código-fonte.
Impact: Quem lê o repositório tem as credenciais de produção; rotação exige deploy.
Recommendation: Configuração por variáveis de ambiente e rotação dos valores expostos.

### [CRITICAL] God Class
File: src/AppManager.js:4-139
Description: Uma classe cria o banco, semeia dados, registra rotas, processa pagamento, matricula, audita, gera relatório financeiro e deleta usuários.
Impact: Nenhuma parte é testável em isolamento; qualquer mudança toca tudo.
Recommendation: Separar em config, models, controllers, views/routes e middlewares por domínio.

### [CRITICAL] Cartão e chave de pagamento em log, hash de senha caseiro
File: src/AppManager.js:45, 68; src/utils.js:17-23
Description: O checkout imprime número do cartão e a chave do gateway no console; a senha do usuário é "hasheada" com base64 repetido e truncado em 10 caracteres.
Impact: Dados de pagamento vazam para logs e senhas são trivialmente reversíveis/colidíveis.
Recommendation: Nunca logar cartão/chave; hash de senha com scrypt (crypto nativo) e salt.

### [CRITICAL] Deleção sem integridade e relatório administrativo aberto
File: src/AppManager.js:80-129, 131-137
Description: DELETE /api/users/:id apaga o usuário deixando matrículas e pagamentos órfãos; GET /api/admin/financial-report expõe receita e alunos sem autenticação.
Impact: Banco inconsistente e dados financeiros/pessoais públicos.
Recommendation: Deleção em cascata transacional das matrículas/pagamentos do usuário; proteger relatório e deleção com autenticação JWT e autorização por papel admin (login emite token assinado).

### [HIGH] Callback hell com contadores manuais
File: src/AppManager.js:28-78, 80-129
Description: Checkout e relatório aninham callbacks em 4-5 níveis e controlam conclusão com contadores pending--.
Impact: Fluxo difícil de seguir, erros engolidos e risco de resposta duplicada/ausente.
Recommendation: async/await com models baseados em Promises e error handler centralizado.

### [HIGH] Estado global mutável
File: src/utils.js:9-15, 25
Description: Cache global sem expiração e totalRevenue global exportados e mutados por qualquer módulo.
Impact: Estado compartilhado imprevisível entre requisições e impossível de testar.
Recommendation: Remover estado global sem função real; cache, se necessário, encapsulado com TTL.

### [HIGH] Regra de negócio dentro das rotas
File: src/AppManager.js:28-78
Description: O handler de checkout valida, decide aprovação do pagamento, cria usuário, matricula, cobra, audita e responde, tudo no mesmo bloco.
Impact: Regra acoplada ao HTTP e ao banco, sem reuso nem teste unitário.
Recommendation: Controller de checkout orquestrando models; rota só traduz HTTP.

### [MEDIUM] Queries N+1 no relatório financeiro
File: src/AppManager.js:83-128
Description: Para cada curso consulta matrículas; para cada matrícula, usuário e pagamento, um a um.
Impact: Queries crescem com cursos × matrículas; relatório lento conforme a base cresce.
Recommendation: Uma query com JOINs e agrupamento em memória.

### [MEDIUM] Validação fraca e payload críptico
File: src/AppManager.js:29-35
Description: Campos usr/eml/pwd/c_id/card sem validação de tipo/formato além de presença parcial; senha nem é exigida.
Impact: Entradas inválidas chegam ao banco/pagamento e o contrato é difícil de consumir.
Recommendation: Validar presença e tipos no controller, mantendo os nomes de campo por compatibilidade e documentando o contrato.

### [MEDIUM] Erros inconsistentes sem handler centralizado
File: src/AppManager.js:35, 38, 41, 48, 51, 55, 70, 84
Description: Erros ora texto puro ora JSON, status variando sem padrão e nenhum middleware de erro; erros de audit_logs são ignorados.
Impact: Clientes não conseguem tratar erros de forma confiável.
Recommendation: Middleware de erro centralizado e respostas padronizadas, preservando status/mensagens atuais onde são contrato.

### [LOW] Nomenclatura críptica
File: src/AppManager.js:29-33, 52, 89-90
Description: Variáveis u, e, p, cid, cc, enrId, c escondem a intenção.
Impact: Leitura e manutenção mais lentas, maior chance de troca de variável.
Recommendation: Nomes que expressam intenção (userName, email, courseId, cardNumber).

### [LOW] Magic values e código morto
File: src/AppManager.js:18-21, 46; src/utils.js:10, 25
Description: Seed com senha conhecida, regra de aprovação "cartão começa com 4" embutida no handler e totalRevenue exportado sem uso.
Impact: Regras escondidas e ruído no código.
Recommendation: Constantes nomeadas, seed documentado como dado de demonstração e remoção do código morto.

================================
Total: 12 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y

## Resolução na Fase 3 (cruzamento CRITICAL/HIGH)

Todos os findings CRITICAL e HIGH acima foram corrigidos no código final,
nenhum encerrado só com justificativa: credenciais por ambiente, God Class
separada em MVC, cartão/chave fora dos logs com scrypt, deleção em cascata
e relatório financeiro + deleção protegidos por JWT com papel admin
(sem token 401, token forjado 401, usuário comum 403, admin 200),
async/await, estado global removido e regra no controller.
