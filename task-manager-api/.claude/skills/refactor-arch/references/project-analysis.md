# Análise de Projeto — Heurísticas de Detecção

Objetivo da Fase 1: identificar linguagem, framework, banco de dados, domínio
e arquitetura atual **a partir de evidências do repositório**, sem assumir a
stack de antemão.

## 1. Inventário de arquivos

- Liste os arquivos-fonte por extensão, ignorando `node_modules/`, `.venv/`,
  `venv/`, `__pycache__/`, `.git/`, `dist/`, `build/` e arquivos de lock
  (`package-lock.json`, `poetry.lock` etc. servem só como evidência de versão).
- Conte arquivos e linhas de código-fonte: esses números vão para o resumo
  da Fase 1 e para o cabeçalho do relatório da Fase 2.

## 2. Detecção de linguagem e framework

| Evidência | Linguagem | Framework provável |
|---|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile` com `flask` | Python | Flask |
| `requirements.txt`/`pyproject.toml` com `django` | Python | Django |
| `requirements.txt`/`pyproject.toml` com `fastapi` | Python | FastAPI |
| `package.json` com `express` | JavaScript/Node.js | Express |
| `package.json` com `@nestjs/core` | TypeScript/Node.js | NestJS |
| `package.json` com `fastify` | JavaScript/Node.js | Fastify |
| `pom.xml` / `build.gradle` com `spring-boot` | Java | Spring Boot |
| `Gemfile` com `rails` | Ruby | Ruby on Rails |
| `composer.json` com `laravel/framework` | PHP | Laravel |
| `go.mod` | Go | (ver imports: gin, echo, chi, net/http) |

Confirme no código: imports de entrada (`from flask import Flask`,
`require('express')`, `@SpringBootApplication`) e o entry point
(`app.py`, `main.py`, `src/app.js`, `server.js`, `index.js`).
Registre a versão declarada no manifesto de dependências.

## 3. Detecção de banco de dados

- Imports/drivers: `sqlite3`, `psycopg`, `mysql`, `pymongo`, `mongoose`,
  `sequelize`, `prisma`, `flask_sqlalchemy`, `typeorm`.
- Strings de conexão e variáveis: `DATABASE_URL`, `SQLALCHEMY_DATABASE_URI`,
  `new sqlite3.Database(...)`, `createConnection(...)`.
- Tabelas/entidades: `CREATE TABLE`, classes `db.Model`, schemas do ORM,
  arquivos de migration. Liste os nomes encontrados.

## 4. Detecção de domínio

- Nomes de rotas/endpoints, tabelas e entidades revelam o domínio
  (ex.: `/produtos`, `/pedidos` → e-commerce; `/tasks`, `/users` → task
  manager; `/api/checkout`, `courses`, `enrollments` → LMS com checkout).
- README do projeto, quando existir, confirma o domínio — mas confira
  contra o código, que é a fonte de verdade.

## 5. Mapeamento da arquitetura atual

Responda, com evidência de arquivo:

1. Onde as rotas são registradas? (um arquivo só? blueprints/routers?)
2. Onde mora a regra de negócio? (controllers, services, models, tudo junto?)
3. Onde mora o acesso a dados? (SQL solto nas rotas? models? repositórios?)
4. Onde mora a configuração? (constantes no código? variáveis de ambiente?)
5. Há separação de camadas reconhecível (MVC, camadas, monolito sem camadas)?
6. Qual é o entry point e como a aplicação sobe? (script de start, porta)

Classifique em uma frase, por exemplo:

- "Monolítica — tudo em 4 arquivos, sem separação de camadas"
- "God Class única concentrando rotas, negócio e banco"
- "Organização parcial — models/routes/services, mas regra presa nas rotas"

## 6. Saída da Fase 1

Imprima o bloco `PHASE 1: PROJECT ANALYSIS` definido no SKILL.md com os
valores detectados. Se alguma informação não for detectável, escreva
"não identificado" em vez de inventar.
