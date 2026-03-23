# PaceCoach

**Seu tecnico de corrida autonomo via WhatsApp, 100% operado por IA.**

PaceCoach e um coach de corrida que opera inteiramente via WhatsApp, combinando o rigor de planilha do RUNNA, a inteligencia de dados do Garmin Coach e a personalizacao de uma assessoria humana -- sem nenhum humano na operacao.

## Features

- **Onboarding conversacional** -- setup completo em 5-10 mensagens
- **VDOT Calculator** -- sistema Jack Daniels com paces personalizados
- **Planos semanais periodizados** -- 5 fases (Base, Early Quality, Transition Quality, Final Quality, Taper)
- **Check-in pos-treino** -- adaptacao dinamica baseada em feedback
- **Deteccao de overtraining** -- monitoramento via Garmin + check-ins
- **Tapering pre-prova** -- protocolo Mujika & Padilla
- **Modo Alimentacao** (roadmap) -- lembretes nutricionais integrados ao treino
- **Conversa livre 24/7** -- pergunte qualquer coisa sobre corrida

## Tech Stack

- **Backend**: FastAPI (Python 3.12)
- **IA**: Claude API (Anthropic) com tool use
- **Messaging**: WhatsApp Cloud API (Meta)
- **Database**: SQLite + SQLAlchemy (async)
- **Scheduler**: APScheduler

## Quick Start

```bash
# Instalar dependencias
poetry install

# Configurar variaveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais

# Rodar o servidor
poetry run fastapi dev app/main.py --host 0.0.0.0 --port 8000

# Acessar docs interativos
open http://localhost:8000/docs
```

## Documentacao

- [Documentacao Tecnica](docs/TECHNICAL_DOCS.md) -- arquitetura, APIs, fluxos de dados, deploy
- [Documentacao de Produto](docs/PRODUCT_DOCS.md) -- features, jornada do usuario, roadmap, pricing
- [Plano de Produto Original](PRODUCT_PLAN.md) -- plano detalhado com fundamentos cientificos

## Endpoints

| Metodo | Path | Descricao |
|--------|------|-----------|
| `GET` | `/` | Info da API |
| `GET` | `/healthz` | Health check |
| `GET` | `/docs` | Swagger UI |
| `POST` | `/api/chat` | Simular conversa (teste) |
| `POST` | `/api/vdot` | Calculadora VDOT |
| `POST` | `/api/generate-plan` | Gerar plano semanal |
| `GET` | `/api/user/{phone}` | Perfil do usuario |
| `GET` | `/api/users` | Listar usuarios |
| `GET/POST` | `/webhook` | Webhook WhatsApp |

## Licenca

Privado - Todos os direitos reservados.
