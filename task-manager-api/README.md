# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Após a refatoração com a skill `refactor-arch`, o código segue MVC em `src/` (`config/`, `models/`, `controllers/`, `views/`, `middlewares/`, `services/`, `utils/`), com `app.py` como entry point.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

Autenticação: `POST /login` devolve JWT assinado (segredo `JWT_SECRET` por
ambiente); envie `Authorization: Bearer <token>`. Cadastro e login são
públicos; demais rotas exigem token; relatórios e criação/edição de
categorias exigem `admin`/`manager`; deleções de usuário/categoria exigem
`admin` (seed: joao@email.com é admin). Sem token ou token inválido: 401;
sem papel: 403.
