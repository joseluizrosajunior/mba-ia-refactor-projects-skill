# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

Após a refatoração com a skill `refactor-arch`, o código segue MVC em `src/` (`config/`, `models/`, `controllers/`, `views/`, `middlewares/`), com `app.py` como entry point. Configuração e segredos vêm de variáveis de ambiente.
