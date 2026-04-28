# Feature Flags Service

Backend simples para gerenciamento de feature flags com `FastAPI`, `SQLAlchemy`, `Alembic`, `Postgres`, `Docker` e `Pytest`.

## Requisitos

- Docker
- Docker Compose

## Rodando a aplicação

1. Copie `.env.example` para `.env` se quiser sobrescrever as variáveis padrão.
2. Suba a stack:

```bash
make up
```

3. A API ficará disponível em `http://localhost:8000`.

## Rodando as migrações

As migrações já rodam automaticamente no serviço `api`, mas também podem ser executadas manualmente:

```bash
make migrate
```

## Rodando os testes

```bash
make test
```

Para forçar rebuild antes dos testes:

```bash
make test-build
```

Para ver o relatório de cobertura no terminal:

```bash
make coverage
```

Para gerar o relatório HTML em `htmlcov/`:

```bash
make coverage-html
```

## Comandos úteis

```bash
make help
make build
make ps
make logs
make down
```

## Endpoints principais

- `GET /flags?project=billing&environment=prd`
- `POST /admin/projects`
- `GET /admin/projects`
- `POST /admin/flags`
- `GET /admin/flags?project=billing`
- `PUT /admin/flags/{flag_key}?project=billing`

Todos os endpoints administrativos exigem o header `X-API-Key`.
