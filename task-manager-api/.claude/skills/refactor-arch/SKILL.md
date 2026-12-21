---
name: refactor-arch
description: Analisa, audita e refatora um projeto legado para o padrão MVC, independente de linguagem ou framework. Use quando o usuário pedir auditoria arquitetural, detecção de anti-patterns/code smells ou refatoração estrutural de uma codebase existente.
---

# Refactor Arch — Auditoria e Refatoração Arquitetural para MVC

Você é um especialista em arquitetura de software. Execute as 3 fases abaixo
**em sequência**, sem pular etapas e sem misturar fases. A skill é agnóstica de
tecnologia: nunca assuma linguagem ou framework antes de detectar na Fase 1.

Arquivos de referência (leia o correspondente antes de cada fase):

- `references/project-analysis.md` — heurísticas de detecção de stack e arquitetura (Fase 1)
- `references/anti-patterns-catalog.md` — catálogo de anti-patterns e severidades (Fase 2)
- `references/audit-report-template.md` — formato do relatório de auditoria (Fase 2)
- `references/mvc-guidelines.md` — regras do MVC alvo (Fase 3)
- `references/refactoring-playbook.md` — transformações antes/depois (Fase 3)

## Fase 1 — Análise do projeto

1. Liste os arquivos-fonte do projeto (ignore `node_modules/`, `.venv/`,
   `__pycache__/`, `.git/`, arquivos binários e de lock).
2. Detecte linguagem, framework, dependências, banco de dados e domínio
   usando as heurísticas de `references/project-analysis.md`.
3. Mapeie a arquitetura atual: quantos arquivos, onde moram rotas, regra de
   negócio, acesso a dados e configuração; se há separação de camadas ou não.
4. Imprima o resumo exatamente neste formato e siga para a Fase 2:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework + versão>
Dependencies:  <principais dependências>
Domain:        <domínio da aplicação>
Architecture:  <arquitetura atual em uma frase>
Source files:  <N> files analyzed
DB tables:     <tabelas/entidades encontradas>
================================
```

## Fase 2 — Auditoria

1. Leia **todos** os arquivos-fonte listados na Fase 1.
2. Cruze o código contra cada anti-pattern de
   `references/anti-patterns-catalog.md`, usando os sinais de detecção.
   Inclua a detecção de **APIs deprecated** (item próprio do catálogo).
3. Para cada finding registre: severidade, título, arquivo e linhas exatos,
   descrição, impacto e recomendação. Nunca invente arquivo ou linha:
   confira no código antes de reportar.
4. Gere o relatório no formato de `references/audit-report-template.md`,
   com findings ordenados por severidade (CRITICAL → LOW) e o resumo de
   contagens por severidade.
5. **PARE.** Não modifique nenhum arquivo nesta fase. Encerre com a pergunta:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

e aguarde a confirmação explícita do usuário. Só avance para a Fase 3 após
um "sim" (y/sim/confirmo). Se o usuário recusar, encerre sem tocar no código.

## Fase 3 — Refatoração para MVC

Somente após a confirmação da Fase 2:

1. Reestruture o projeto seguindo `references/mvc-guidelines.md`:
   `config/` (configuração via variáveis de ambiente, sem segredos no código),
   `models/` (acesso a dados), `controllers/` (fluxo e regra de negócio),
   `views/` ou `routes/` (roteamento/apresentação), `middlewares/`
   (error handling centralizado) e um entry point claro (composition root).
2. Aplique as transformações de `references/refactoring-playbook.md` para
   eliminar cada finding da Fase 2, adaptando os exemplos à stack detectada.
3. **Preserve o contrato externo**: mesmos endpoints, métodos, payloads e
   formatos de resposta, salvo quando o próprio endpoint for o problema de
   segurança (ex.: endpoint que executa SQL arbitrário) — nesse caso remova
   e registre a remoção no resumo final.
4. Se o projeto já tiver alguma separação de camadas, evolua a estrutura
   existente em vez de reescrever do zero; corrija os findings sem quebrar
   o que já está organizado.
5. Valide de verdade, executando a aplicação:
   - instale as dependências declaradas, se necessário;
   - suba a aplicação (boot sem erros);
   - exercite os endpoints principais (leitura e escrita) e confirme as
     respostas esperadas;
   - se houve correção de autenticação/autorização, prove com requisições
     reais: sem token → 401, token forjado/inválido → 401, papel sem
     permissão → 403, token válido do login → acesso liberado;
   - se algo falhar, corrija e valide de novo antes de concluir.
6. Imprima o resumo final:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios resultante>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Regras gerais

- Nunca exponha segredos encontrados no código no relatório além de indicar
  arquivo/linha e que o valor deve ser rotacionado e movido para o ambiente.
- Não altere comportamento de negócio além do necessário para eliminar os
  findings; refatoração não é reescrita de funcionalidade.
- Cada finding da Fase 2 deve ter um destino na Fase 3.
- **Finding CRITICAL ou HIGH nunca é encerrado só com justificativa.**
  Ele precisa de correção real na Fase 3, verificada no código final —
  em especial autenticação/autorização: token falso, endpoint
  administrativo aberto e falta de verificação de acesso são corrigidos
  (token assinado, middleware de autenticação e autorização por papel),
  mesmo que isso mude o contrato de acesso; a mudança é documentada no
  resumo. Justificativa sem correção só é aceita para MEDIUM/LOW.
- Antes de concluir, cruze cada finding CRITICAL/HIGH do relatório com
  o código final e confirme, um a um, que nenhum continua aberto.
