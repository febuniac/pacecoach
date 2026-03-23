# PaceCoach - Documentacao Tecnica

## Arquitetura do Sistema

---

## 1. Visao Geral

O PaceCoach e um coach de corrida autonomo operado 100% por IA via WhatsApp. A arquitetura segue um modelo **event-driven** onde mensagens do WhatsApp disparam o pipeline de processamento de IA, e **cron jobs** entregam planos e relatorios periodicamente.

```
                                    +------------------+
                                    |   Meta WhatsApp  |
                                    |   Cloud API      |
                                    +--------+---------+
                                             |
                                    Webhook (HTTPS)
                                             |
+------------------+            +------------v-----------+            +------------------+
|                  |            |                        |            |                  |
|   APScheduler    +----------->     FastAPI Backend     +----------->   Claude API      |
|   (Cron Jobs)    |            |     (Python 3.12)      |            |   (Anthropic)    |
|                  |            |                        |            |                  |
+------------------+            +------------+-----------+            +------------------+
                                             |
                                    +--------v---------+
                                    |    SQLite DB      |
                                    |  (SQLAlchemy ORM) |
                                    +------------------+
```

### Stack Tecnologico

| Componente | Tecnologia | Versao |
|-----------|------------|--------|
| **Framework Web** | FastAPI | ^0.135.1 |
| **Linguagem** | Python | ^3.12 |
| **IA / LLM** | Claude (Anthropic) | claude-sonnet-4-20250514 |
| **Banco de Dados** | SQLite + aiosqlite | ^0.22.1 |
| **ORM** | SQLAlchemy (async) | ^2.0.48 |
| **HTTP Client** | httpx | ^0.28.1 |
| **Scheduler** | APScheduler | ^3.11.2 |
| **Messaging** | WhatsApp Cloud API | v21.0 |
| **Gerenciador de pacotes** | Poetry | - |
| **Config** | python-dotenv | ^1.2.2 |

---

## 2. Estrutura do Projeto

```
pacecoach/
|-- app/
|   |-- __init__.py
|   |-- main.py                    # Entrypoint FastAPI, lifespan, scheduler
|   |-- core/
|   |   |-- __init__.py
|   |   |-- config.py              # Settings (env vars)
|   |   |-- database.py            # SQLAlchemy engine, session, Base
|   |-- models/
|   |   |-- __init__.py
|   |   |-- user.py                # User model (perfil, VDOT, goals, etc.)
|   |   |-- conversation.py        # Historico de mensagens
|   |   |-- workout.py             # Treinos planejados e executados
|   |   |-- weekly_plan.py         # Planos semanais
|   |-- routers/
|   |   |-- __init__.py
|   |   |-- whatsapp.py            # Webhook WhatsApp (GET verify + POST messages)
|   |   |-- test_chat.py           # Endpoints de teste (chat, VDOT, plans, users)
|   |-- services/
|   |   |-- __init__.py
|   |   |-- coach_ai.py            # Integracao Claude com tool use
|   |   |-- vdot.py                # Motor VDOT (Jack Daniels)
|   |   |-- training_plan.py       # Gerador de planos periodizados
|   |   |-- whatsapp.py            # Client WhatsApp Cloud API
|   |   |-- scheduler.py           # Jobs agendados (planos + relatorios)
|-- tests/
|-- .env                           # Variaveis de ambiente (NAO commitar)
|-- pyproject.toml                 # Dependencias Poetry
|-- pacecoach.db                   # SQLite database (dev)
```

---

## 3. Modelos de Dados (Database Schema)

### 3.1 User

Tabela principal do corredor. Armazena perfil completo, VDOT, paces, objetivos, estado de onboarding e assinatura.

| Campo | Tipo | Descricao |
|-------|------|-----------|
| `id` | Integer (PK) | ID unico |
| `whatsapp_number` | String (unique) | Numero WhatsApp (+5511...) |
| `name` | String | Nome do corredor |
| **Perfil de Corrida** | | |
| `experience_level` | String | beginner, intermediate, advanced, elite |
| `weekly_km` | Float | Volume semanal atual (km) |
| `running_days_per_week` | Integer | Dias de treino por semana |
| `preferred_days` | JSON | Ex: ["tue", "wed", "thu", "sat"] |
| `blocked_days` | JSON | Ex: ["mon"] |
| **VDOT & Paces** | | |
| `vdot` | Float | VDOT calculado |
| `reference_race_distance` | String | Distancia de referencia (5K, 10K, 21K, 42K) |
| `reference_race_time_seconds` | Integer | Tempo da prova de referencia |
| `easy_pace_min` / `easy_pace_max` | String | Faixa de pace facil (ex: "5:35") |
| `marathon_pace` | String | Pace de maratona |
| `threshold_pace` | String | Pace de limiar |
| `interval_pace` | String | Pace de VO2max |
| `repetition_pace` | String | Pace de repeticao |
| **Objetivo** | | |
| `goal_type` | String | complete_distance, improve_pace, consistency, race_prep |
| `goal_distance` | String | 5K, 10K, 21K, 42K |
| `goal_race_name` | String | Nome da prova |
| `goal_race_date` | DateTime | Data da prova |
| **Saude** | | |
| `health_notes` | Text | Lesoes, limitacoes, condicoes |
| **Assinatura** | | |
| `subscription_plan` | String | free, pro |
| `stripe_customer_id` | String | ID Stripe (futuro) |
| `stripe_subscription_id` | String | ID assinatura Stripe (futuro) |
| **Garmin** | | |
| `garmin_connected` | Boolean | Garmin conectado? |
| `garmin_oauth_token` | String | Token OAuth Garmin (futuro) |
| **Onboarding** | | |
| `onboarding_step` | Integer | Step atual (0-9) |
| `onboarding_complete` | Boolean | Onboarding finalizado? |
| **Plano de Treino** | | |
| `current_phase` | String | base, early_quality, transition_quality, final_quality, taper |
| `current_week` | Integer | Semana atual do plano |
| `total_weeks` | Integer | Total de semanas |
| `plan_start_date` | DateTime | Inicio do plano |
| **Timestamps** | | |
| `created_at` | DateTime | Criacao |
| `updated_at` | DateTime | Ultima atualizacao |
| `last_message_at` | DateTime | Ultima mensagem recebida |

### 3.2 Conversation

Historico completo de mensagens entre usuario e IA.

| Campo | Tipo | Descricao |
|-------|------|-----------|
| `id` | Integer (PK) | ID unico |
| `user_id` | Integer (FK -> users) | Referencia ao usuario |
| `role` | String | "user" ou "assistant" |
| `content` | Text | Conteudo da mensagem |
| `created_at` | DateTime | Timestamp |

### 3.3 Workout

Cada treino individual (planejado e executado).

| Campo | Tipo | Descricao |
|-------|------|-----------|
| `id` | Integer (PK) | ID unico |
| `user_id` | Integer (FK -> users) | Referencia ao usuario |
| **Contexto do Plano** | | |
| `week_number` | Integer | Semana do plano |
| `day_of_week` | String | mon, tue, wed... |
| `phase` | String | Fase de periodizacao |
| **Planejado** | | |
| `workout_type` | String | easy_run, long_run, intervals, tempo, threshold, fartlek, recovery, strides, race_pace, rest |
| `description` | Text | Descricao formatada do treino |
| `planned_distance_km` | Float | Distancia planejada |
| `planned_duration_min` | Integer | Duracao planejada |
| `planned_pace` | String | Pace alvo |
| `planned_zone` | String | Zona de treino |
| `workout_details` | JSON | Detalhes estruturados (intervalos, etc.) |
| **Executado** | | |
| `completed` | Boolean | Treino completado? |
| `actual_distance_km` | Float | Distancia real |
| `actual_duration_min` | Float | Duracao real |
| `actual_pace` | String | Pace real |
| `actual_avg_hr` | Integer | FC media |
| **Check-in** | | |
| `pse` | Integer | PSE 1-10 |
| `checkin_notes` | Text | Notas pos-treino |
| `pain_reported` | Boolean | Dor reportada? |
| `pain_location` | String | Local da dor |
| **Garmin** | | |
| `garmin_activity_id` | String | ID da atividade Garmin |
| `garmin_data` | JSON | Dados completos Garmin |

### 3.4 WeeklyPlan

Plano semanal gerado e enviado ao usuario.

| Campo | Tipo | Descricao |
|-------|------|-----------|
| `id` | Integer (PK) | ID unico |
| `user_id` | Integer (FK -> users) | Referencia ao usuario |
| `week_number` | Integer | Numero da semana |
| `phase` | String | Fase de periodizacao |
| `total_volume_km` | Float | Volume total da semana |
| `focus` | String | Foco da semana |
| `plan_data` | JSON | Plano estruturado completo |
| `plan_message` | Text | Mensagem formatada enviada |
| `sent` | Integer | 0=nao enviado, 1=enviado |
| `sent_at` | DateTime | Quando foi enviado |
| `created_at` | DateTime | Criacao |

### Diagrama de Relacionamentos

```
Users (1) ---< Conversations (N)
Users (1) ---< Workouts (N)
Users (1) ---< WeeklyPlans (N)
```

---

## 4. API Endpoints

### 4.1 WhatsApp Webhook

**Prefixo:** `/webhook`

| Metodo | Path | Descricao |
|--------|------|-----------|
| `GET` | `/webhook` | Verificacao do webhook pela Meta. Valida `hub.verify_token` e retorna `hub.challenge`. |
| `POST` | `/webhook` | Recebe mensagens do WhatsApp. Processa via Claude e responde automaticamente. |

**Fluxo do POST `/webhook`:**
```
1. Recebe payload do WhatsApp
2. Parseia mensagem (text, interactive, button)
3. Busca/cria usuario no banco
4. Salva mensagem no historico
5. Carrega historico de conversa (ultimas 20 msgs)
6. Envia para Claude API com contexto do usuario + tools
7. Aplica atualizacoes de perfil retornadas pela IA
8. Salva plano se gerado
9. Salva resposta da IA no historico
10. Envia resposta via WhatsApp Cloud API
11. Retorna {"status": "ok"}
```

### 4.2 Endpoints de Teste/Admin

**Prefixo:** `/api`

| Metodo | Path | Descricao | Body |
|--------|------|-----------|------|
| `POST` | `/api/chat` | Simula conversa WhatsApp | `{"phone": "+55...", "message": "Oi"}` |
| `POST` | `/api/vdot` | Calcula VDOT e paces | `{"distance": "10k", "time": "55:00"}` |
| `POST` | `/api/generate-plan` | Gera plano semanal | `{"phone": "+55..."}` |
| `GET` | `/api/user/{phone}` | Perfil completo + historico | - |
| `GET` | `/api/users` | Lista todos os usuarios | - |

### 4.3 Endpoints Utilitarios

| Metodo | Path | Descricao |
|--------|------|-----------|
| `GET` | `/` | Info da API (nome, versao, endpoints) |
| `GET` | `/healthz` | Health check |
| `GET` | `/docs` | Swagger UI (documentacao interativa) |

---

## 5. Servicos (Business Logic)

### 5.1 Coach AI (`services/coach_ai.py`)

Motor de IA que processa mensagens usando Claude com **tool use**.

**System Prompt:**
- Personalidade: portugues brasileiro, informal, encorajador, conciso
- Conhecimento tecnico: 5 zonas, 80/20, VDOT, periodizacao, overtraining, tapering
- Regras de seguranca: nunca recomendar treinos que causem lesao, priorizar saude
- Fluxo de onboarding: 10 steps sequenciais

**Tools disponiveis para o Claude:**

| Tool | Descricao | Input |
|------|-----------|-------|
| `calculate_vdot_and_paces` | Calcula VDOT a partir de resultado de prova | distance, time_str |
| `generate_training_plan` | Gera plano semanal personalizado | vdot, experience_level, running_days, week_number, total_weeks, base_volume_km |
| `update_user_profile` | Atualiza perfil do corredor | name, experience_level, weekly_km, goal_type, etc. |

**Fluxo de processamento:**
```
1. Verifica se API key existe (fallback se nao)
2. Constroi contexto do usuario (perfil, VDOT, fase, etc.)
3. Monta historico de conversa (ultimas 20 mensagens)
4. Chama Claude API com system prompt + tools + mensagens
5. Loop de tool use (max 5 iteracoes):
   a. Se Claude pediu tool -> executa tool -> retorna resultado
   b. Se Claude terminou -> extrai texto da resposta
6. Retorna: response_text + profile_updates + plan_generated
```

### 5.2 VDOT Calculator (`services/vdot.py`)

Implementacao da tabela VDOT de Jack Daniels (Running Formula, 4th Edition).

**Funcionalidades:**
- Calculo de VDOT por interpolacao (distancias: 5K, 10K, 21K, 42K)
- Tabela completa de VDOT 30-70
- Paces de treino para 5 tipos: Easy, Marathon, Threshold, Interval, Repetition
- Predicoes de prova para todas as distancias
- Determinacao automatica de nivel de experiencia

**Funcoes principais:**

| Funcao | Input | Output |
|--------|-------|--------|
| `calculate_vdot(distance, time_seconds)` | Distancia + tempo | VDOT (float) |
| `get_training_paces(vdot)` | VDOT | Dict com paces + predicoes |
| `time_to_seconds(time_str)` | "55:00" ou "1:45:00" | Segundos (int) |
| `seconds_to_pace(secs)` | Segundos/km | "5:35" |
| `determine_experience_level(vdot)` | VDOT | beginner/intermediate/advanced/elite |

### 5.3 Training Plan Generator (`services/training_plan.py`)

Gerador de planos semanais periodizados baseado em ciencia do esporte.

**Fundamentos cientificos:**
- Jack Daniels' Running Formula (VDOT, fases)
- Stephen Seiler - modelo polarizado 80/20
- Mujika & Padilla - tapering

**5 Fases de Periodizacao:**

| Fase | Volume | Qualidade | Tipos de Treino |
|------|--------|-----------|-----------------|
| Base | 85% -> 100% (ramp) | 0 sessoes | easy, long, recovery |
| Early Quality | 100% | 1 sessao | + tempo, strides, fartlek |
| Transition Quality | 100% | 2 sessoes | + threshold, intervals |
| Final Quality | 95% | 2 sessoes | + race_pace |
| Taper | 60% | 1 sessao | easy, strides, race_pace |

**Logica de geracao:**
1. Calcula volume da semana (base * volume_factor * deload_factor)
2. Aloca Long Run (~30% do volume, fim de semana)
3. Aloca treinos de qualidade (conforme fase)
4. Preenche dias restantes com Easy/Recovery runs
5. Semana de deload a cada 4 semanas (-30% volume, -1 qualidade)

**Tipos de treinos de qualidade por fase:**
- **Early Quality**: Tempo Run (blocos no limiar)
- **Transition Quality**: VO2max Intervals (5x1000m) + Threshold Intervals
- **Final Quality**: Race Pace blocks (especifico para distancia alvo) + Threshold
- **Taper**: Strides + Race Pace leve

### 5.4 WhatsApp Service (`services/whatsapp.py`)

Client para WhatsApp Cloud API (Meta Graph API v21.0).

**Funcoes:**

| Funcao | Descricao |
|--------|-----------|
| `send_message(to, text)` | Envia mensagem de texto (com split automatico em 4000 chars) |
| `send_interactive_buttons(to, body, buttons)` | Envia mensagem com botoes interativos (max 3) |
| `parse_incoming_message(body)` | Parseia webhook payload (text, interactive, button) |

### 5.5 Scheduler (`services/scheduler.py`)

Jobs agendados via APScheduler (AsyncIOScheduler).

| Job | Schedule | Descricao |
|-----|----------|-----------|
| `send_weekly_plans` | Segunda 10:00 UTC (7:00 BRT) | Gera e envia plano semanal para todos os usuarios com onboarding completo |
| `send_weekly_reports` | Domingo 23:00 UTC (20:00 BRT) | Gera e envia relatorio semanal (treinos completados, volume, PSE media) |

---

## 6. Integracao Claude API

### 6.1 Modelo e Configuracao

- **Modelo**: `claude-sonnet-4-20250514`
- **Max tokens**: 1024 por resposta
- **Tool use**: 3 tools definidas (VDOT, plano, perfil)
- **Max iteracoes de tool use**: 5 por mensagem

### 6.2 System Prompt

O system prompt define:
- **Personalidade**: Portugues brasileiro, informal, encorajador, conciso
- **Conhecimento tecnico**: Zonas de treino, 80/20, VDOT, periodizacao, overtraining, tapering
- **Regras de seguranca**: Priorizacao de saude, limites de progressao, disclaimer medico
- **Fluxo de onboarding**: 10 steps sequenciais (nome -> experiencia -> objetivo -> prova -> disponibilidade -> pace -> garmin -> saude -> confirmacao -> plano)

### 6.3 Contexto do Usuario

Cada mensagem enviada ao Claude inclui o contexto completo do usuario:
- Nome, nivel, volume semanal
- VDOT e paces calculados
- Objetivo e distancia alvo
- Prova e data
- Dias de treino
- Fase atual e semana
- Notas de saude
- Plano de assinatura

### 6.4 Tool Use Flow

```
User Message
    |
    v
Claude analisa mensagem + contexto
    |
    +--> Precisa de tool? --> Sim --> Executa tool --> Retorna resultado --> Claude continua
    |                                                                            |
    +--> Nao --> Gera resposta direta                                            |
                    |                                                            |
                    v                                                            v
            Resposta final (texto + profile_updates + plan_generated)
```

---

## 7. Variaveis de Ambiente

```env
# Anthropic (Claude AI)
ANTHROPIC_API_KEY=sk-ant-api03-...

# WhatsApp Cloud API (Meta)
WHATSAPP_VERIFY_TOKEN=pacecoach_verify_token_2026
WHATSAPP_ACCESS_TOKEN=EAAM3mdx...
WHATSAPP_PHONE_NUMBER_ID=1008783225658486

# Database
DATABASE_URL=sqlite+aiosqlite:///./pacecoach.db

# Claude Model (opcional, default: claude-sonnet-4-20250514)
CLAUDE_MODEL=claude-sonnet-4-20250514
```

**Notas:**
- O token do WhatsApp temporario expira em 24h. Para producao, usar System User token (permanente).
- Se `DATABASE_URL` nao estiver definido e `/data` existir (Fly.io), usa `/data/app.db`.
- A `ANTHROPIC_API_KEY` precisa ter creditos. Sem creditos, o sistema usa fallback com respostas pre-configuradas.

---

## 8. Como Rodar Localmente

### Pre-requisitos
- Python 3.12+
- Poetry

### Setup

```bash
# Clonar o projeto
cd pacecoach

# Instalar dependencias
poetry install

# Configurar variaveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais

# Rodar o servidor
poetry run fastapi dev app/main.py --host 0.0.0.0 --port 8000
```

### Testar sem WhatsApp

O endpoint `/api/chat` permite simular conversas sem precisar do WhatsApp:

```bash
# Primeira mensagem (cria usuario e inicia onboarding)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"phone": "+5511999999999", "message": "Oi, quero comecar a correr"}'

# Calcular VDOT
curl -X POST http://localhost:8000/api/vdot \
  -H "Content-Type: application/json" \
  -d '{"distance": "10k", "time": "55:00"}'

# Ver perfil do usuario
curl http://localhost:8000/api/user/+5511999999999

# Listar todos os usuarios
curl http://localhost:8000/api/users
```

### Expor para WhatsApp (desenvolvimento)

Para receber webhooks do WhatsApp em desenvolvimento, usar um tunnel:

```bash
# Opcao 1: localtunnel
npx --yes localtunnel --port 8000

# Opcao 2: ngrok
ngrok http 8000
```

Depois configurar a URL no Meta Developer Dashboard:
- Callback URL: `https://<tunnel-url>/webhook`
- Verify Token: `pacecoach_verify_token_2026`

---

## 9. Deploy

### 9.1 Fly.io (com volume persistente)

```bash
# Login
fly auth login

# Criar app
fly launch --name pacecoach

# Criar volume para SQLite
fly volumes create pacecoach_data --size 1 --region gru

# Deploy
fly deploy

# Configurar secrets
fly secrets set ANTHROPIC_API_KEY=sk-ant-...
fly secrets set WHATSAPP_ACCESS_TOKEN=EAAM3mdx...
fly secrets set WHATSAPP_PHONE_NUMBER_ID=100878...
fly secrets set WHATSAPP_VERIFY_TOKEN=pacecoach_verify_token_2026
```

### 9.2 Alternativas

| Provider | Vantagem | Consideracao |
|----------|----------|--------------|
| **Railway** | Deploy simples, PostgreSQL incluso | Plano gratuito limitado |
| **Render** | Free tier, auto-deploy do GitHub | Sleep apos 15min inatividade (free) |
| **Heroku** | Ecossistema maduro | Sem free tier |
| **AWS (ECS/Lambda)** | Escalabilidade | Mais complexo de configurar |

### 9.3 Producao (checklist)

- [ ] Migrar de SQLite para PostgreSQL
- [ ] Gerar System User token permanente (WhatsApp)
- [ ] Configurar HTTPS com dominio proprio
- [ ] Adicionar monitoramento (Sentry, DataDog)
- [ ] Configurar backup automatico do banco
- [ ] Rate limiting nos endpoints
- [ ] Verificacao de negocio no Meta Business Manager
- [ ] Registrar numero de telefone real (nao usar test number)

---

## 10. Fluxo de Dados

### 10.1 Mensagem Recebida (WhatsApp -> Sistema)

```
WhatsApp User
    |
    | (envia mensagem)
    v
Meta WhatsApp Cloud API
    |
    | POST /webhook (JSON payload)
    v
FastAPI Router (whatsapp.py)
    |
    |-- parse_incoming_message() -> {phone, message, type}
    |-- _get_or_create_user(phone)
    |-- Save message to Conversation table
    |-- Load conversation history (last 20)
    |-- Build user context dict
    v
Coach AI Service (coach_ai.py)
    |
    |-- Build system prompt + user context
    |-- Call Claude API with tools
    |-- Process tool calls (VDOT, plan, profile)
    |-- Return {response_text, profile_updates, plan_generated}
    v
FastAPI Router (whatsapp.py)
    |
    |-- Apply profile updates to User
    |-- Save WeeklyPlan + Workouts (if generated)
    |-- Save assistant response to Conversation
    |-- send_message(phone, response_text) via WhatsApp API
    v
WhatsApp User (recebe resposta)
```

### 10.2 Plano Semanal (Cron -> Usuario)

```
APScheduler (Monday 10:00 UTC)
    |
    v
send_weekly_plans()
    |
    |-- Query: users WHERE onboarding_complete AND vdot IS NOT NULL
    |-- For each user:
    |   |-- Calculate phase, volume, week
    |   |-- generate_weekly_plan()
    |   |-- format_plan_message()
    |   |-- Save WeeklyPlan + Workouts
    |   |-- Update user.current_week, current_phase
    |   |-- send_message(phone, formatted_plan)
    v
WhatsApp Users (recebem plano)
```

### 10.3 Relatorio Semanal (Cron -> Usuario)

```
APScheduler (Sunday 23:00 UTC)
    |
    v
send_weekly_reports()
    |
    |-- Query: active users
    |-- For each user:
    |   |-- Query workouts da semana
    |   |-- Calcular: completados, volume, PSE media
    |   |-- Gerar relatorio formatado
    |   |-- send_message(phone, report)
    v
WhatsApp Users (recebem relatorio)
```

---

## 11. Seguranca

### 11.1 Autenticacao

- **WhatsApp Webhook**: Verificacao via `hub.verify_token`
- **Claude API**: API key em variavel de ambiente
- **WhatsApp Cloud API**: Bearer token em variavel de ambiente
- **Endpoints de teste**: Atualmente abertos (adicionar auth para producao)

### 11.2 Dados Sensiveis

- Credenciais armazenadas em `.env` (nao versionado)
- Nunca logar tokens completos
- Dados de saude do usuario no banco (considerar criptografia para producao)

### 11.3 Limites e Validacoes

- Mensagens WhatsApp: split automatico em 4000 chars
- Historico de conversa: ultimas 20 mensagens enviadas ao Claude
- Tool use: max 5 iteracoes por mensagem
- Timeout HTTP: 30 segundos para chamadas WhatsApp API

---

## 12. Proximos Passos Tecnicos

### Fase 2 - Garmin Integration
- OAuth 2.0 com Garmin Health API
- Webhook para receber atividades automaticamente
- Parsing de metricas: FC, HRV, sono, Body Battery, stress
- Deteccao de overtraining baseada em metricas Garmin

### Fase 3 - Modo Alimentacao (Novo)
- Upload de plano alimentar via WhatsApp (imagem/PDF/texto)
- Parsing de plano alimentar com Claude Vision
- Geracao de lembretes personalizados (horarios de refeicoes)
- Integracao com plano de treino (pre/pos-treino nutrition)
- Modelo de dados: tabelas NutritionPlan, MealReminder

### Fase 4 - Monetizacao
- Integracao Stripe para assinatura Pro
- Webhook Stripe para gerenciar status de assinatura
- Feature gating por plano (free vs pro)
- Analytics de uso e retencao

### Fase 5 - Escala
- Migrar para PostgreSQL
- Cache de sessoes Claude (Redis)
- Queue de mensagens (Celery/RabbitMQ)
- Monitoramento e alertas (Sentry, Prometheus)
- Auto-scaling horizontal
