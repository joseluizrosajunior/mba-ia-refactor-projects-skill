# Template do Relatório de Auditoria (Fase 2)

Use exatamente este formato. Findings ordenados por severidade
(CRITICAL → HIGH → MEDIUM → LOW); dentro da mesma severidade, por arquivo.
Cada finding com arquivo e linhas exatos conferidos no código.

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome do projeto>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Título do anti-pattern>
File: <arquivo>:<linha-início>-<linha-fim>
Description: <o que foi encontrado, com evidência concreta>
Impact: <consequência prática>
Recommendation: <correção proposta na Fase 3>

### [HIGH] <Título do anti-pattern>
File: <arquivo>:<linha>
Description: ...
Impact: ...
Recommendation: ...

[... demais findings, sempre da maior para a menor severidade ...]

================================
Total: <N> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Regras de preenchimento:

- O resumo (`Summary`) conta os findings por severidade e deve bater com a
  lista e com o `Total`.
- Um mesmo anti-pattern recorrente em vários lugares pode virar um único
  finding listando todos os arquivos/linhas, desde que a evidência esteja
  completa.
- Findings de APIs deprecated citam a API obsoleta e o equivalente moderno.
- Não inclua valores de segredos no relatório; cite arquivo/linha e a
  necessidade de rotação.
- A pergunta final é obrigatória: a Fase 3 só começa após confirmação.
