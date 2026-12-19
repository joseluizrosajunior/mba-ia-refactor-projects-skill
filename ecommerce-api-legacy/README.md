# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

Após a refatoração com a skill `refactor-arch`, o código segue MVC em `src/` (`config/`, `models/`, `controllers/`, `views/`, `middlewares/`, `services/`), com `src/app.js` como entry point. Configuração e segredos vêm de variáveis de ambiente.
