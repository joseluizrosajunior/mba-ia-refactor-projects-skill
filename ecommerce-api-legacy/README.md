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

Autenticação: `POST /api/login` com `{"email","password"}` devolve JWT
assinado (segredo `JWT_SECRET` por ambiente); envie
`Authorization: Bearer <token>`. Checkout é público; relatório financeiro
e deleção de usuário exigem papel `admin` (seed:
leonan@fullcycle.com.br). Sem token ou token inválido: 401; sem papel: 403.
