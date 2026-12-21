# Guidelines de Arquitetura — MVC Alvo

Estrutura alvo da Fase 3, adaptável a qualquer stack (Flask, Express, etc.).
Os nomes de pasta seguem a convenção da linguagem, mas as responsabilidades
são as mesmas.

```
src/
├── config/        # configuração e constantes (ambiente, sem segredos)
├── models/        # acesso a dados e entidades, um arquivo por domínio
├── controllers/   # fluxo da aplicação e regra de negócio, um por domínio
├── views/         # roteamento/apresentação (routes em APIs REST)
├── middlewares/   # error handling centralizado e transversais
├── services/      # (opcional) integrações externas: e-mail, pagamento, notificação
└── app.<ext>      # entry point / composition root
```

## Responsabilidades por camada

### Config

- Toda configuração vem de variáveis de ambiente com defaults seguros de
  desenvolvimento (`os.environ.get("SECRET_KEY", ...)`,
  `process.env.PORT || 3000`).
- Nenhum segredo, senha ou chave no código-fonte.
- Constantes de domínio (status válidos, limites, taxas) nomeadas aqui ou no
  módulo do domínio — sem magic numbers espalhados.

### Models

- Única camada que fala com o banco: queries (sempre parametrizadas),
  entidades e serialização segura (nunca expor senha/hash).
- Um model por domínio/entidade (`produto_model`, `user_model`,
  `course_model`), com funções/métodos coesos: listar, buscar, criar,
  atualizar, deletar.
- Sem conhecimento de HTTP: nada de `request`/`res` dentro de model.
- Senhas com hash apropriado (Werkzeug/bcrypt/scrypt), nunca texto puro.

### Controllers

- Concentram o fluxo: recebem dados já extraídos da requisição, validam,
  chamam models/services, decidem o resultado (sucesso, não encontrado,
  conflito) e devolvem dados + status para a view.
- Regra de negócio mora aqui (ou em services chamados daqui), não nas rotas.
- Validação de entrada única e reutilizável, com mensagens consistentes.
- Sem SQL direto e sem montar resposta HTTP detalhada.

### Views / Routes

- Só tradução HTTP: registrar rotas, extrair parâmetros/body, chamar o
  controller e serializar a resposta (JSON) com o status retornado.
- Nenhuma regra de negócio, nenhuma query, nenhuma decisão de fluxo além do
  mapeamento para HTTP.
- Em Flask: Blueprints por domínio. Em Express: `Router` por domínio.

### Middlewares

- Error handling centralizado: exceções viram resposta padronizada
  (`{"erro": "..."}`), sem vazar detalhes internos; o detalhe vai para o log.
- Transversais (CORS, parsing de JSON, autenticação quando existir) ficam
  aqui ou na composição do app, não repetidos por rota.

### Entry point (composition root)

- Um único arquivo claro que cria a aplicação, registra rotas/middlewares,
  inicializa o banco e sobe o servidor na porta configurada.
- Sem regra de negócio e sem endpoints escondidos no entry point.

## Regras de dependência

- Views → Controllers → Models/Services. Nunca o inverso.
- Models não importam controllers nem views; controllers não importam views.
- Config é importado por quem precisa; config não importa ninguém do projeto.

## Contrato externo

- Endpoints, métodos, payloads e formatos de resposta são preservados na
  refatoração, exceto endpoints cuja existência é o próprio problema de
  segurança (SQL arbitrário, reset sem autenticação) — esses são removidos
  e a remoção é registrada no resumo da Fase 3.

## Validação obrigatória ao final

1. A aplicação sobe sem erros a partir do entry point documentado.
2. Endpoints principais de leitura e escrita respondem como antes.
3. Nenhum finding CRITICAL ou HIGH permanece aberto: justificativa sem
   correção não encerra finding dessas severidades. MEDIUM/LOW podem ser
   justificados explicitamente.
4. Autenticação/autorização fazem parte da estrutura alvo quando a
   auditoria apontar ausência: token assinado (segredo por ambiente),
   middleware de autenticação nas rotas sensíveis e autorização por
   papel nas rotas administrativas, validados com 401/403 reais.
