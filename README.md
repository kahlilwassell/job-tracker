# job-tracker

AI-assisted job application tracker. Paste a posting and Claude turns it into a structured
record, then track status, contacts and documents. Built with FastAPI, React/TypeScript,
Postgres and AWS serverless.

**Status:** first thin slice. You can add an application and list them, locally and (once
AWS is set up) deployed. Sign-in, status changes, contacts, documents and the AI posting
parser come next.

## Repository layout

```
api/     FastAPI service (Python 3.13, SQLAlchemy 2, Alembic, pytest, uv, Ruff, mypy)
web/     React + TypeScript SPA (Vite, TanStack Query, typed client from OpenAPI, Vitest)
infra/   Terraform: bootstrap (state, ECR, GitHub OIDC role), modules (api, web), envs/dev
.github/ CI on every PR; manual deploy to dev
```

## How it fits together

```
Browser ──► CloudFront ──┬── /*      ──► S3 (static React build)
                         └── /api/*  ──► API Gateway (HTTP API) ──► Lambda (FastAPI container)
                                                                         │
                                                                         ▼
                                                          Postgres (serverless free tier, e.g. Neon)
```

The browser only ever talks to one origin and calls `/api/...`. Locally the Vite dev server
proxies `/api` to FastAPI on port 8000, so the frontend code is identical in both places and
there is no CORS to configure.

## Local development

Prerequisites: Docker, [uv](https://docs.astral.sh/uv/), Node 22+.

```bash
# 1. Postgres + migrations + API with hot reload on http://localhost:8000
docker compose up --build

# 2. Web app with hot reload on http://localhost:5173
cd web && npm install && npm run dev
```

API docs (Swagger UI) are at http://localhost:8000/docs.

Prefer to run the API outside Docker? Start only the database and use uv:

```bash
docker compose up -d db
cd api
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

### Everyday commands

| Task | API (`cd api`) | Web (`cd web`) |
| --- | --- | --- |
| Tests | `uv run pytest` | `npm test` |
| Lint | `uv run ruff check .` | `npm run lint` |
| Format | `uv run ruff format .` | |
| Type check | `uv run mypy` | `npm run typecheck` |

API tests run against a real Postgres database (`jobtracker_test`, created by Docker Compose),
so start `docker compose up -d db` first.

### Changing the database schema

1. Edit the models in `api/app/models.py`.
2. `uv run alembic revision --autogenerate -m "describe the change"`
3. Read the generated file in `api/alembic/versions/` and fix anything autogenerate missed.
4. `uv run alembic upgrade head`

CI runs `alembic check`, which fails if models and migrations disagree.

### Changing the API contract

The web client is typed from FastAPI's OpenAPI schema. After changing a route or schema:

```bash
cd web && npm run gen:api
```

This rewrites `web/src/api/openapi.json` and `schema.d.ts`. Any frontend code that no longer
matches the API becomes a TypeScript error. CI fails if you forget to regenerate.

## Authentication

The web app signs in with standard OpenID Connect (authorization code + PKCE) and sends the
access token with every API call. The API verifies the token in `get_current_user`
(`api/app/auth.py`): signature against the provider's published keys, issuer, expiry, and that
it was issued to this app. Every repository function takes the user, so rows are always scoped
to their owner.

- `AUTH_MODE=dev` (local default): every request is a fixed "dev" user, and the web app skips
  sign-in while `VITE_OIDC_AUTHORITY` and `VITE_OIDC_CLIENT_ID` are unset.
- `AUTH_MODE=jwt` (deployed default): needs `OIDC_ISSUER` and `OIDC_CLIENT_ID`, and the app
  refuses to start without them.
- The app also refuses to start with `AUTH_MODE=dev` when `ENVIRONMENT` is `dev` or `prod`, so
  a deployed API can never be accidentally open.

**The provider itself is not chosen yet**, so nothing sets those values in AWS. Any account the
provider lets in gets its own empty tracker, so sign-up must be closed there.

## Deploying to AWS

Nothing here has been applied, and the first deploy needs a sign-in provider (see above).
These are the one-time steps. Everything regional lives in `us-east-2`, the only region this
AWS project can create resources in. On your Mac you need the AWS CLI and
[Terraform](https://developer.hashicorp.com/terraform/install) 1.10 or newer.

1. **Bootstrap the AWS project** from your machine:
   ```bash
   export AWS_PROFILE=job-tracker
   aws sts get-caller-identity   # check that you are signed in
   cd infra/bootstrap
   terraform init && terraform apply
   ```
   This creates the Terraform state bucket, the ECR repository, and an IAM role that GitHub
   Actions can assume with OIDC (no long-lived AWS keys anywhere). Keep its local
   `terraform.tfstate` file safe.
2. **Create the database** on [Neon](https://neon.com) in AWS US East 2 (Ohio). Copy the
   *direct* connection string (turn connection pooling off, because migrations need a direct
   connection), then store it straight from the clipboard so it stays out of your shell history:
   ```bash
   aws ssm put-parameter --region us-east-2 --type SecureString \
     --name /job-tracker/dev/database-url --value "$(pbpaste)"
   ```
3. **Configure GitHub:** under Settings > Secrets and variables > Actions > Variables, add
   these from `terraform output`. They are identifiers, not secrets.

   | Variable | Bootstrap output |
   | --- | --- |
   | `AWS_DEPLOY_ROLE_ARN` | `github_deploy_role_arn` |
   | `ECR_REPOSITORY_URL` | `ecr_repository_url` |
   | `TF_STATE_BUCKET` | `state_bucket` |
4. **Deploy:** run the *Deploy (dev)* workflow from the Actions tab. It builds and pushes the
   API image, runs migrations, applies Terraform, uploads the web build and smoke-tests
   `/api/health`. If a run fails partway, fix the cause and run it again.

Expected idle cost is a few cents a month (ECR storage, S3, Route 53 if you add a domain).
Lambda, API Gateway and CloudFront stay inside their free tiers at single-user traffic.

Commit the `.terraform.lock.hcl` files that `terraform init` creates on your machine; they pin
the exact provider build.

### Known trade-offs to revisit

- The Lambda receives `DATABASE_URL` as an environment variable, which means the value is
  stored in Terraform state (encrypted in S3). Reading it from SSM at runtime would avoid that.
- The deploy role uses `PowerUserAccess` plus IAM rights limited to `job-tracker-*` roles.
  A hand-written least-privilege policy is tighter.
- One environment (`dev`) for now; `prod` is a copy of `infra/envs/dev` with its own state key.
