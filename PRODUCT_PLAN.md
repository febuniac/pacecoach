# PaceCoach - Plano de Produto
## Seu técnico de corrida autônomo via WhatsApp, 100% operado por IA

---

## 1. Visão do Produto

**PaceCoach** é um coach de corrida autônomo que opera inteiramente via WhatsApp, combinando:
- O rigor de planilha do **RUNNA** (planos estruturados por distância/objetivo)
- A inteligência de dados do **Garmin Coach** (adaptação diária baseada em métricas de saúde e performance)
- A personalização de uma **assessoria humana** (conversa natural, ajustes por contexto de vida)

**Sem nenhum humano na operação.** A IA é o coach.

### Proposta de Valor Central
> "Uma assessoria de corrida completa no seu WhatsApp por uma fração do preço — que lê seus dados do relógio, entende como você está se sentindo, e adapta seu treino automaticamente." (Disponível 24/7)

### Por que WhatsApp?
- **Brasil**: 99% dos smartphones têm WhatsApp instalado
- **Taxa de abertura**: 98% (vs 20% email)
- **Barreira zero**: não precisa baixar app, criar conta, aprender interface nova
- **Conversa natural**: o corredor fala como fala com um coach humano
- **Áudio**: suporta mensagens de voz (futuro: interpretação de áudio)

---

## 2. Personas & Público-Alvo

### Persona Primária: "O Corredor Dedicado"
- **Perfil**: 28-55 anos, corre 3-5x/semana, já fez pelo menos uma prova (5K/10K/21K)
- **Dor**: Quer evoluir mas não sabe montar planilha, assessoria humana custa R$300-600/mês
- **Dispositivo**: Garmin (Forerunner 55/245/265/955, Venu, etc.)
- **Motivação**: Melhorar pace, completar distâncias maiores, PR em provas
- **Disposição a pagar**: R$29-79/mês

### Persona Secundária: "O Iniciante Motivado"
- **Perfil**: 18-40 anos, sedentário ou corredor casual, quer começar a correr com método
- **Dor**: Não sabe por onde começar, tem medo de lesão
- **Dispositivo**: Pode ou não ter Garmin (funciona sem relógio também)
- **Motivação**: Saúde, emagrecimento, completar primeira prova
- **Disposição a pagar**: R$19-39/mês

### Persona Terciária: "O Maratonista Experiente"
- **Perfil**: 25-55 anos, já fez maratonas, busca PR e periodização avançada
- **Dor**: Quer otimização fina de treino, tapering preciso, prevenção de overtraining
- **Dispositivo**: Garmin avançado (Forerunner 955/965, Fenix, Enduro)
- **Motivação**: BQ, sub-3, sub-3:30, PR em maratonas
- **Disposição a pagar**: R$49-99/mês

---

## 3. Conhecimento de Treinamento Esportivo (Motor da IA)

### 3.1 Sistema de Zonas de Treino

O PaceCoach usa um modelo de **5 zonas** baseado em limiares fisiológicos (LT1 e LT2), aplicável via FC, pace ou PSE (Percepção Subjetiva de Esforço):

| Zona | Nome | % FC Max | PSE (1-10) | Objetivo Fisiológico |
|------|------|----------|------------|---------------------|
| Z1 | Recuperação | 50-60% | 1-2 | Recuperação ativa, fluxo sanguíneo |
| Z2 | Aeróbio (Easy) | 60-70% | 3-4 | Base aeróbia, eficiência lipídica, capilarização |
| Z3 | Tempo/Moderado | 70-80% | 5-6 | Limiar aeróbio (LT1), resistência muscular |
| Z4 | Limiar (Threshold) | 80-90% | 7-8 | Limiar anaeróbio (LT2), tolerância ao lactato |
| Z5 | VO2max/Anaeróbio | 90-100% | 9-10 | Potência aeróbia máxima, velocidade |

### 3.2 Distribuição de Intensidade: Regra 80/20

Baseado na pesquisa de Stephen Seiler e no modelo polarizado:
- **80%** do volume em Z1-Z2 (corrida fácil/conversação)
- **20%** do volume em Z4-Z5 (treinos de qualidade)
- Z3 usada com parcimônia (evitar "zona cinza")

### 3.3 Tipos de Treino

| Tipo | Zona | Descrição | Exemplo |
|------|------|-----------|---------|
| **Easy Run** | Z1-Z2 | Corrida leve, base aeróbia | 40-60min Z2 |
| **Long Run** | Z2 | Corrida longa, resistência | 90-150min Z2 |
| **Tempo Run** | Z3-Z4 | Ritmo sustentado no limiar | 20-40min Z3-Z4 |
| **Threshold/Cruise Intervals** | Z4 | Intervalos no limiar | 4x8min Z4, rec 2min |
| **VO2max Intervals** | Z5 | Intervalos curtos alta intensidade | 5x1000m Z5, rec 3min |
| **Fartlek** | Z2-Z4 | Variação de ritmo livre | Alternâncias em corrida contínua |
| **Strides** | Z5 | Acelerações curtas pós easy run | 6x100m aceleração |
| **Recovery Run** | Z1 | Recuperação ativa | 20-30min Z1 |
| **Race Pace** | Variável | Simulação do ritmo de prova | Blocos no pace-alvo |

### 3.4 Sistema VDOT (Jack Daniels)

O PaceCoach calcula o **VDOT** do corredor para definir paces de treino:

- **Input**: tempo recente em prova (5K, 10K, 21K, 42K) ou teste de campo
- **Output**: paces para cada tipo de treino:
  - **Easy pace** (E): conversação
  - **Marathon pace** (M): ritmo de maratona
  - **Threshold pace** (T): ritmo de limiar (~60min sustentável)
  - **Interval pace** (I): ritmo VO2max (~12min sustentável)
  - **Repetition pace** (R): ritmo de velocidade pura

**Exemplo** (VDOT 45 ≈ maratona ~3:36):
- E: 5:35-6:07/km
- M: 5:05/km
- T: 4:44/km
- I: 4:20/km
- R: 4:02/km

### 3.5 Periodização (Modelo de Fases)

Baseado em Jack Daniels e ciência moderna de periodização:

```
┌─────────────────────────────────────────────────────────────────┐
│                    MACROCICLO (16-24 semanas)                    │
├──────────┬──────────┬──────────┬──────────┬─────────────────────┤
│  FASE 1  │  FASE 2  │  FASE 3  │  FASE 4  │      FASE 5        │
│  Base/FI │   EQ     │   TQ     │   FQ     │    Taper + Prova    │
│ 4-6 sem  │ 4-6 sem  │ 4-6 sem  │ 3-4 sem  │    2-3 sem          │
├──────────┼──────────┼──────────┼──────────┼─────────────────────┤
│ Volume ↑ │ Volume = │ Volume = │ Volume ↓ │    Volume ↓↓        │
│ Intensid │ Intensid │ Intensid │ Intensid │    Intensidade =    │
│   baixa  │  média   │  alta    │  pico    │    mantém qualidade │
│          │          │          │          │    reduz volume      │
│ Easy runs│ +Tempo   │ +VO2max  │ +Race    │    Sharpening       │
│ Long runs│ +Strides │ +Threshold│ +Pace   │    Freshness        │
│ Força    │ +Fartlek │ +Intervals│+Simulado│                     │
└──────────┴──────────┴──────────┴──────────┴─────────────────────┘
```

**Fase 1 - Base/Foundation & Injury Prevention (FI)**: Construção de volume aeróbio gradual (regra dos 10%/semana), fortalecimento, mobilidade, corridas fáceis e longas.

**Fase 2 - Early Quality (EQ)**: Introdução de trabalho de qualidade leve (tempo runs, strides, fartlek), manutenção de volume.

**Fase 3 - Transition Quality (TQ)**: Intervalos de VO2max, threshold runs, aumento de intensidade com volume estável.

**Fase 4 - Final Quality (FQ)**: Treinos específicos de prova (race pace), simulados, pico de intensidade.

**Fase 5 - Taper**: Redução progressiva de volume (40-60% em 2-3 semanas), manutenção de intensidade para "sharpening", foco em descanso e nutrição.

### 3.6 Microciclo Semanal (Exemplo para corredor intermediário, 5x/semana)

```
Segunda:   Descanso ou Cross-training
Terça:     Treino de Qualidade 1 (Intervals/Threshold) - Z4-Z5
Quarta:    Easy Run - Z2
Quinta:     Treino de Qualidade 2 (Tempo/Fartlek) - Z3-Z4
Sexta:     Descanso ou Easy Run curto - Z1-Z2
Sábado:    Long Run - Z2 (com progressão eventual)
Domingo:   Recovery Run ou Descanso - Z1
```

**Regras do microciclo**:
- Nunca 2 dias de qualidade consecutivos
- Long run seguido de recovery/descanso
- Semana de descarga a cada 3-4 semanas (redução de 20-30% do volume)

### 3.7 Detecção de Overtraining

Indicadores monitorados (via Garmin + check-in):

| Indicador | Fonte | Alerta |
|-----------|-------|--------|
| **HRV (RMSSD)** | Garmin | Queda >10% na média de 7 dias vs 30 dias |
| **FC de repouso** | Garmin | Aumento >5 bpm vs baseline |
| **Qualidade do sono** | Garmin + self-report | Score <60 ou <6h por 3+ noites |
| **Body Battery** | Garmin | Manhã <30 por 3+ dias |
| **Stress Score** | Garmin | Média >50 por 3+ dias |
| **PSE vs performance** | Check-in | PSE alta (8+) com pace abaixo do esperado |
| **Humor/motivação** | Check-in | Relato de desmotivação, irritabilidade |
| **Dores/desconfortos** | Check-in | Dor persistente >3 dias |
(SONO?)

**Ações automáticas**:
1. **Alerta amarelo** (2-3 indicadores): Reduzir intensidade, sugerir recovery
2. **Alerta vermelho** (4+ indicadores): Reduzir volume 40-50%, cancelar treinos de qualidade, sugerir descanso
3. **Protocolo de retorno**: Reintrodução gradual em 1-2 semanas

### 3.8 Tapering (Protocolo Pré-Prova)

Baseado em pesquisa de Mujika & Padilla:

| Semana antes da prova | Redução de Volume | Intensidade | Frequência |
|-----------------------|-------------------|-------------|------------|
| 3 semanas | -20-25% | Mantém | Mantém |
| 2 semanas | -40-50% | Mantém (com redução leve) | -1 sessão |
| 1 semana | -60-70% | 1-2 sessões curtas de qualidade | -2 sessões |
| Últimos 2-3 dias | Descanso ou trote leve | Strides curtos | Mínimo |

---

## 4. Jornada do Usuário & Features

### 4.1 Onboarding Conversacional (WhatsApp)

O corredor adiciona o número do PaceCoach e inicia uma conversa. O onboarding é feito 100% via chat em linguagem natural.

```
Fluxo de Onboarding (5-10 mensagens):

1. BOAS-VINDAS
   "Oi! Eu sou o PaceCoach, seu coach de corrida por IA. 🏃‍♂️
    Vou montar um plano personalizado pra você.
    Me conta: qual é o seu nome?"

2. EXPERIÊNCIA
   "Prazer, [Nome]! Há quanto tempo você corre?
    E quantos km por semana você faz hoje, mais ou menos?"

3. OBJETIVO
   "Muito bom! Qual é seu objetivo principal agora?
    - Completar uma distância (5K, 10K, 21K, 42K)
    - Melhorar meu pace/tempo
    - Correr com consistência e saúde
    - Preparar para uma prova específica"

4. PROVA (se aplicável)
   "Tem alguma prova marcada? Se sim, qual e quando?"

5. DISPONIBILIDADE
   "Quantos dias por semana você consegue treinar?
    E tem preferência de dias? (ex: não posso segunda)"

6. PACE/REFERÊNCIA
   "Me fala seu melhor tempo recente em alguma distância.
    Ex: 'fiz 10K em 55 minutos mês passado'"
   → Calcula VDOT e define paces

7. DISPOSITIVO
   "Você usa Garmin? Se sim, posso conectar para ler seus
    treinos automaticamente e adaptar seu plano com dados reais."
   → Link OAuth para Garmin Connect

8. SAÚDE
   "Tem alguma lesão, limitação ou condição de saúde
    que eu deva considerar?"

9. CONFIRMAÇÃO
   "Perfeito! Aqui está seu perfil:
    [resumo visual]
    Posso gerar seu primeiro plano semanal?"

10. PLANO GERADO
    "Aqui está seu plano para esta semana! 📋
     [plano formatado bonito]
     Depois de cada treino, me conta como foi!"
```

### 4.2 Plano Semanal

Enviado toda segunda-feira (ou dia configurado) via WhatsApp:

```
📋 Seu plano da semana - Semana 4/16 (Fase: Base)

📊 Volume alvo: 38 km | Foco: Base aeróbia

Terça 🟢 Easy Run
  → 7 km | Z2 | Pace: 5:40-6:10/km | ~42 min

Quarta 🔴 Intervalos
  → 10 km total
  → Aquec: 2km fácil
  → 5x 1000m @ 4:45/km (Z4) | Rec: 2min trote
  → Volta à calma: 2km fácil

Quinta 🟢 Easy Run
  → 6 km | Z2 | Pace: 5:40-6:10/km | ~36 min

Sábado 🔵 Long Run
  → 14 km | Z2 | Pace: 5:50-6:20/km | ~85 min

Domingo 🟡 Recovery
  → 4 km | Z1 | Pace: 6:20-7:00/km | ~28 min

💡 Dica da semana: Nas corridas fáceis, tente manter
uma conversa. Se não consegue falar frases completas,
está rápido demais!

Boa semana de treinos! 💪
```

### 4.3 Check-in Pós-Treino

Após cada treino (detectado via Garmin ou manual), o PaceCoach envia um check-in:

```
CENÁRIO 1: Com Garmin conectado
─────────────────────────────
"Vi que você completou o treino de intervalos! 🎯
 → 10.2 km | 48 min | FC média: 162 bpm
 → Splits dos intervalos: 4:42, 4:45, 4:48, 4:50, 4:53

Você cumpriu o objetivo! Os 3 primeiros intervalos
ficaram ótimos. Nos últimos 2, o pace caiu um pouco
e a FC subiu — normal na fase de base.

Como você se sentiu? (1-10 ou me conta em texto)"

CENÁRIO 2: Sem Garmin
─────────────────────
"E aí, como foi o treino de hoje? 🏃‍♂️
 Me conta:
 - Conseguiu completar?
 - Como se sentiu? (1 = muito fácil, 10 = exaustivo)
 - Alguma dor ou desconforto?"
```

**Respostas em linguagem natural aceitas**:
- "Foi tranquilo, fiz tudo certinho"
- "Tava meio cansado, parei no 4o intervalo"
- "Senti dor no joelho direito"
- "Não consegui treinar, tive um dia corrido"
- "Mandei ver! Me senti ótimo"
- Áudio (futuro)

### 4.4 Adaptação Dinâmica

O plano é ajustado em tempo real com base em:

| Trigger | Ação da IA |
|---------|-----------|
| Treino perdido | Reagenda ou remove, ajusta volume semanal |
| PSE muito alta (8-10) por 2+ treinos | Reduz intensidade do próximo treino de qualidade |
| PSE muito baixa (1-3) por 2+ treinos | Sugere aumento de pace/volume |
| Pace melhorando consistentemente | Recalcula VDOT e atualiza paces |
| HRV caindo + sono ruim | Troca treino de qualidade por easy/recovery |
| Lesão reportada | Pausa plano, sugere cross-training, protocolo de retorno |
| Viagem/evento pessoal | Adapta semana com treinos mais curtos ou flexíveis |
| Semana de descarga | Redução automática a cada 3-4 semanas |
| Prova se aproximando | Ativa protocolo de tapering |

### 4.5 Inteligência Conversacional

O corredor pode conversar livremente com o PaceCoach:

```
Exemplos de interações:

Corredor: "Essa semana tô viajando a trabalho, só consigo treinar quarta e sábado"
PaceCoach: "Entendido! Ajustei sua semana:
  Quarta → Treino de qualidade (intervalos)
  Sábado → Long run de 12km
  Volume reduzido pra 22km. Sem stress, uma semana mais leve
  não vai atrapalhar seu progresso!"

Corredor: "To sentindo meu joelho meio estranho faz 2 dias"
PaceCoach: "Obrigado por me contar! Vou ajustar:
  → Próximos 3 dias: descanso total de corrida
  → Pode fazer: bike/natação se não doer
  → Se melhorar: voltamos com easy run curto
  → Se piorar ou não melhorar em 5 dias: recomendo procurar
    um fisioterapeuta/ortopedista.
  Me atualiza em 3 dias como está! 🙏"

Corredor: "Quero fazer a São Silvestre em dezembro"
PaceCoach: "Boa! São Silvestre = 15km em 31/12.
  Faltam 18 semanas. Vou montar um macrociclo:
  - 6 semanas de base
  - 5 semanas de construção
  - 4 semanas de qualidade específica
  - 3 semanas de taper
  Posso gerar o novo plano agora?"
```

### 4.6 Relatórios e Insights

**Relatório Semanal** (enviado domingo à noite):
```
📊 Resumo da semana 4/16

✅ Treinos completados: 4/5
📏 Volume: 35 km (alvo: 38 km) — 92%
💓 FC média geral: 148 bpm
⏱  Pace médio easy: 5:52/km (semana passada: 5:58/km ✨)
😊 PSE média: 5.2/10
😴 Sono médio: 7.1h | Body Battery manhã: 62

📈 Tendência: Seu pace fácil melhorou 6s/km sem aumento
   de FC. Sua base aeróbia está ficando mais forte!

🎯 Próxima semana: Semana 5 — mesmo foco de base,
   vamos adicionar strides no final das easy runs.
```

**Relatório Mensal** (Pro):
```
📊 Relatório Mensal — Março 2026

Volume total: 158 km (+12% vs fevereiro)
Treinos completados: 18/20 (90%)
VDOT estimado: 45.2 → 46.1 (+0.9)
Paces atualizados:
  Easy: 5:30-6:00/km (era 5:35-6:07)
  Threshold: 4:38/km (era 4:44)

Destaques:
  ✨ Melhor long run do mês: 16km em 1:35
  ✨ Consistência de treino acima de 90%
  ⚠️  Sono abaixo de 7h em 8 noites — tenta priorizar

Projeção para prova (21K em 15/maio):
  → Meta atual viável: 1:45-1:48
  → Se mantiver evolução: 1:42-1:45
```

---

## 5. Modelo de Negócio: Freemium + Pro

### 5.1 Plano Free

| Feature | Incluído |
|---------|----------|
| Onboarding conversacional | ✅ |
| Plano semanal básico (até 3 dias/semana) | ✅ |
| Check-in pós-treino (texto) | ✅ |
| Dicas e orientações gerais | ✅ |
| Relatório semanal simplificado | ✅ |
| Limite de mensagens/mês | 60 mensagens |
| Integração Garmin | ❌ |
| Adaptação dinâmica avançada | ❌ |
| Relatório mensal | ❌ |
| Planos de prova específicos | ❌ |
| Tapering automático | ❌ |
| Detecção de overtraining | ❌ |

### 5.2 Plano Pro

| Feature | Incluído |
|---------|----------|
| Tudo do Free | ✅ |
| Plano semanal completo (até 7 dias) | ✅ |
| Integração Garmin Connect | ✅ |
| Adaptação dinâmica com dados do relógio | ✅ |
| Detecção de overtraining (HRV, sono, etc.) | ✅ |
| Tapering automático pré-prova | ✅ |
| Planos específicos para provas (5K a 42K) | ✅ |
| Relatório mensal detalhado | ✅ |
| Mensagens ilimitadas | ✅ |
| Múltiplas provas/macrociclos | ✅ |
| Prioridade de resposta | ✅ |
| Suporte a cross-training | ✅ |

### 5.3 Pricing

| Plano | Preço (BRL) | Equivalente USD |
|-------|-------------|-----------------|
| **Free** | R$0 | $0 |
| **Pro Mensal** | R$49,90/mês | ~$9/mês |
| **Pro Anual** | R$39,90/mês (R$478,80/ano) | ~$7/mês |

**Comparação com mercado**:
- Assessoria humana: R$300-600/mês
- RUNNA: ~R$60-80/mês (convertido)
- AI Runner (BR): R$29-49/mês
- PaceCoach Pro: R$49,90/mês → **90% mais barato que assessoria humana**

### 5.4 Billing via Stripe

- Checkout via link no WhatsApp (Stripe Payment Link ou Checkout Session)
- Gerenciamento de assinatura via Stripe Customer Portal
- Webhooks para ativar/desativar features Pro
- Trial de 7 dias do Pro (sem cartão para iniciar, com cartão para converter)

---

## 6. Arquitetura Técnica

### 6.1 Stack Proposto

```
┌─────────────────────────────────────────────────────┐
│                   CORREDOR (WhatsApp)                │
└──────────────────────┬──────────────────────────────┘
                       │ WhatsApp Cloud API (Meta)
                       ▼
┌─────────────────────────────────────────────────────┐
│              WEBHOOK RECEIVER (FastAPI)              │
│         Recebe mensagens, valida, enfileira          │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              MESSAGE PROCESSOR (Worker)              │
│   - Contexto do usuário (DB)                        │
│   - Dados Garmin (cache)                            │
│   - Estado da conversa                              │
│   - Plano atual                                     │
│              ↓                                      │
│   ┌─────────────────────────────────────┐           │
│   │   CLAUDE API (Anthropic)            │           │
│   │   - System prompt com contexto      │           │
│   │   - Dados do corredor               │           │
│   │   - Plano atual                     │           │
│   │   - Histórico de treinos            │           │
│   │   - Métricas Garmin                 │           │
│   │   - Tool use para ações             │           │
│   └─────────────────────────────────────┘           │
│              ↓                                      │
│   Ações: gerar plano, adaptar treino,               │
│   interpretar check-in, gerar relatório,            │
│   detectar overtraining, ativar taper               │
└──────────────────────┬──────────────────────────────┘
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
┌──────────────┐ ┌──────────┐ ┌─────────────┐
│  PostgreSQL  │ │  Garmin  │ │   Stripe    │
│              │ │ Connect  │ │             │
│ - Usuários   │ │ Health   │ │ - Checkout  │
│ - Planos     │ │ API      │ │ - Subs      │
│ - Treinos    │ │          │ │ - Webhooks  │
│ - Check-ins  │ │ - Ativid │ │             │
│ - Métricas   │ │ - HR     │ │             │
│ - Conversas  │ │ - Sono   │ │             │
│ - Config     │ │ - HRV    │ │             │
│              │ │ - Stress │ │             │
└──────────────┘ └──────────┘ └─────────────┘
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
┌──────────────────┐    ┌───────────────────┐
│   SCHEDULER      │    │   CRON JOBS       │
│   (Celery/Bull)  │    │                   │
│                  │    │ - Plano semanal    │
│ - Envio plano    │    │ - Relatório        │
│ - Check-ins      │    │ - Sync Garmin      │
│ - Relatórios     │    │ - Overtraining     │
│ - Lembretes      │    │   check            │
└──────────────────┘    └───────────────────┘
```

### 6.2 Componentes Detalhados

#### WhatsApp Cloud API (Meta)
- **Provider**: Meta Cloud API (gratuito para hospedar, paga por mensagem)
- **Custo**: ~R$0,30-0,50 por conversa de 24h (service messages são gratuitas quando iniciadas pelo usuário)
- **Webhook**: recebe mensagens text, image, location, interactive (buttons/lists)
- **Envio**: template messages (para iniciar conversa) + session messages (dentro de 24h)

#### Claude API (Anthropic) - Cérebro da IA
- **Modelo**: Claude Sonnet (custo-benefício) ou Haiku (para respostas rápidas/simples)
- **System Prompt**: Prompt extenso com toda a ciência de treinamento, contexto do usuário, plano atual, e instruções de personalidade
- **Tool Use**: Claude usa tools para:
  - `generate_weekly_plan(user_profile, phase, week_number)`
  - `adapt_plan(trigger, current_plan, user_data)`
  - `calculate_vdot(race_distance, race_time)`
  - `check_overtraining(garmin_metrics, checkin_history)`
  - `generate_report(period, user_data)`
  - `activate_taper(race_date, race_distance)`
- **Context Window**: Últimas 20 mensagens + resumo do perfil + plano atual

#### Garmin Connect Health API
- **Acesso**: Garmin Connect Developer Program (gratuito para devs aprovados)
- **Dados**: activities (corridas), daily summaries, sleep, stress, heart rate, body battery, HRV
- **Integração**: OAuth 2.0 → push/pull de dados
- **Sync**: A cada nova atividade syncada no Garmin Connect, webhook notifica o PaceCoach

#### PostgreSQL (Database)
- **Tabelas principais**:
  - `users`: perfil, VDOT, paces, preferências, status assinatura
  - `training_plans`: plano atual, fase, semana, macrociclo
  - `workouts`: treinos planejados e executados
  - `checkins`: check-ins pós-treino (PSE, notas, sentimento)
  - `garmin_data`: métricas diárias do Garmin
  - `conversations`: histórico de mensagens (últimas N)
  - `subscriptions`: dados do Stripe

#### Stripe
- **Products**: Free, Pro Monthly, Pro Annual
- **Checkout**: Payment Links enviados via WhatsApp
- **Webhooks**: `subscription.created`, `subscription.updated`, `subscription.deleted`, `invoice.paid`, `invoice.payment_failed`
- **Customer Portal**: Link para gerenciar assinatura

### 6.3 Infraestrutura

| Componente | Tecnologia | Custo Estimado |
|-----------|------------|----------------|
| Backend API | FastAPI (Python) | - |
| Worker/Queue | Celery + Redis | - |
| Database | PostgreSQL (Supabase ou RDS) | ~$25/mês |
| Hosting | Railway / Fly.io / AWS ECS | ~$20-50/mês |
| LLM | Claude API (Anthropic) | ~$0,01-0,05/conversa |
| WhatsApp | Meta Cloud API | ~$0,01-0,05/conversa |
| Monitoring | Sentry + Datadog Free | $0-20/mês |
| **Total estimado (1000 usuários)** | | **~$150-300/mês** |

---

## 7. Roadmap de Desenvolvimento

### Fase 0: Foundation (Semanas 1-2)
**Objetivo**: Infraestrutura básica e WhatsApp funcionando

- [ ] Setup do projeto (FastAPI, PostgreSQL, Redis)
- [ ] Integração WhatsApp Cloud API (enviar/receber mensagens)
- [ ] Modelo de dados (users, conversations)
- [ ] Integração Claude API com system prompt básico
- [ ] Deploy básico (Railway/Fly.io)
- [ ] Webhook receiver funcional
- [ ] Teste end-to-end: enviar mensagem → receber resposta inteligente

### Fase 1: MVP (Semanas 3-6)
**Objetivo**: Onboarding + plano semanal + check-ins básicos

- [ ] Fluxo de onboarding conversacional completo
- [ ] Cálculo de VDOT e definição de paces
- [ ] Motor de geração de plano semanal (baseado em perfil)
- [ ] Envio automático de plano semanal (cron)
- [ ] Check-in pós-treino (manual, sem Garmin)
- [ ] Interpretação de linguagem natural nos check-ins
- [ ] Adaptações básicas (treino perdido, PSE alta/baixa)
- [ ] Periodização básica (base → build → peak → taper)

**Entrega**: MVP testável com 10-20 beta testers

### Fase 2: Garmin + Adaptação (Semanas 7-12)
**Objetivo**: Integração Garmin + adaptação dinâmica real

- [ ] OAuth com Garmin Connect
- [ ] Sync de atividades (corridas)
- [ ] Leitura de métricas diárias (FC, sono, stress, HRV, Body Battery)
- [ ] Check-in automático pós-atividade com dados do Garmin
- [ ] Adaptação dinâmica baseada em dados reais
- [ ] Detecção de overtraining (HRV + sono + PSE)
- [ ] Relatório semanal
- [ ] Recálculo automático de VDOT por performance

**Entrega**: Produto funcional com Garmin para 50-100 beta testers

### Fase 3: Monetização (Semanas 13-16)
**Objetivo**: Freemium + Stripe + escala

- [ ] Integração Stripe (checkout, webhooks, portal)
- [ ] Gate de features Free vs Pro
- [ ] Trial de 7 dias
- [ ] Relatório mensal (Pro)
- [ ] Tapering automático (Pro)
- [ ] Planos de prova específicos (Pro)
- [ ] Landing page simples (para SEO e link do WhatsApp)
- [ ] Onboarding de primeiros clientes pagantes

**Entrega**: Produto pronto para lançamento público

### Fase 4: Escala & Refinamento (Semanas 17-24)
**Objetivo**: Polir, escalar, marketing

- [ ] Suporte a múltiplas provas simultâneas
- [ ] Cross-training (sugestões de força/mobilidade)
- [ ] Métricas avançadas (training load, fitness/fatigue)
- [ ] Suporte a Strava (segunda integração)
- [ ] Referral program ("convide um amigo")
- [ ] Mensagens de voz (speech-to-text)
- [ ] Analytics de retenção e uso
- [ ] Otimização de custos de LLM (cache, prompt engineering)

### Fase 5: Visão de Futuro (6+ meses)
- [ ] Suporte a outros idiomas (Espanhol, Inglês)
- [ ] Integração com Apple Watch / Coros / Polar
- [ ] Nutrição básica (hidratação, carb loading pré-prova)
- [ ] Comunidade (grupo de corredores PaceCoach)
- [ ] Parceria com provas/eventos de corrida
- [ ] Coach voice (mensagens de áudio geradas pela IA)
- [ ] Foto de comida → análise nutricional
- [ ] Marketplace de planos premium (ultramaratona, trail, etc.)

---

## 8. Métricas de Sucesso (KPIs)

### Produto
| Métrica | Alvo MVP | Alvo 6 meses | Alvo 12 meses |
|---------|----------|--------------|---------------|
| Usuários registrados | 100 | 2.000 | 10.000 |
| Usuários ativos (MAU) | 50 | 1.000 | 5.000 |
| Taxa de retenção 30d | 40% | 55% | 65% |
| Conversão Free→Pro | - | 8% | 12% |
| NPS | >40 | >50 | >60 |

### Financeiro
| Métrica | Alvo 6 meses | Alvo 12 meses |
|---------|--------------|---------------|
| MRR | R$4.000 | R$30.000 |
| Assinantes Pro | 80 | 600 |
| CAC | R$30 | R$20 |
| LTV | R$300 | R$450 |
| Churn mensal | <8% | <5% |

### Engajamento
| Métrica | Alvo |
|---------|------|
| Mensagens/usuário/semana | >10 |
| Check-ins completados/semana | >3 |
| Treinos completados vs planejados | >75% |
| Tempo de resposta da IA | <10 segundos |

---

## 9. Riscos & Mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Garmin não aprovar acesso à API | Alto | Médio | Começar MVP sem Garmin (manual). Aplicar cedo. Ter Strava como backup |
| Custo de LLM escalar demais | Médio | Médio | Cache de respostas comuns, usar Haiku para mensagens simples, prompt optimization |
| WhatsApp mudar política/preço | Alto | Baixo | Ter arquitetura desacoplada, preparar Telegram como backup |
| Usuários não fazerem check-in | Médio | Alto | Lembretes gentis, gamificação, simplificar (botões rápidos) |
| Plano de treino inadequado → lesão | Alto | Baixo | Disclaimer médico, regras conservadoras hardcoded, limites de progressão |
| Concorrência (AI Runner, etc.) | Médio | Médio | Diferenciação por WhatsApp nativo + Garmin + qualidade da IA |

---

## 10. Considerações Legais & Éticas

1. **Disclaimer médico**: PaceCoach não substitui acompanhamento médico. Em casos de dor, lesão ou condição de saúde, sempre recomendar profissional.
2. **LGPD**: Dados de saúde são sensíveis. Consentimento explícito, criptografia, política de privacidade clara, direito ao apagamento.
3. **Termos de uso**: Limitação de responsabilidade por lesões. O corredor treina por sua conta e risco.
4. **Garmin**: Seguir ToS do Developer Program. Não armazenar dados além do necessário.
5. **WhatsApp**: Seguir políticas de mensagem (não spam, opt-in claro, opção de parar a qualquer momento).

---

## 11. Decisões de Design Chave

### Por que Claude (Anthropic) como LLM?
1. **Qualidade de raciocínio**: Superior em tarefas que exigem análise de dados + personalização
2. **Tool use nativo**: Permite ações estruturadas (gerar plano, calcular VDOT, etc.)
3. **Context window grande**: Comporta perfil do corredor + histórico + plano + ciência
4. **Segurança**: Menos propenso a alucinações com instruções claras
5. **Custo**: Sonnet é custo-efetivo para a qualidade entregue

### Por que FastAPI (Python)?
1. **Ecossistema**: Melhor para data science, cálculos de training load, integração com APIs
2. **Async**: Performance para webhooks e processamento concorrente
3. **Comunidade**: Fácil de recrutar se crescer
4. **Velocidade de desenvolvimento**: Prototipagem rápida para MVP

### Por que PostgreSQL?
1. **Relacional**: Dados de treino são altamente relacionais
2. **JSONB**: Flexibilidade para dados semi-estruturados (métricas Garmin)
3. **Maturidade**: Confiável para dados de saúde
4. **Supabase**: Hosting gerenciado com auth incluso

---

## 12. Próximos Passos Imediatos

1. **Validar a ideia**: Criar landing page simples + lista de espera no WhatsApp
2. **Aplicar para Garmin Connect Developer Program** (leva 2-5 dias para aprovação)
3. **Configurar WhatsApp Business API** (via Meta, criar Business Manager)
4. **Criar conta Anthropic** e prototipar system prompt do coach
5. **Setup do projeto**: FastAPI + PostgreSQL + deploy no Railway
6. **Desenvolver MVP** (Fase 0 + Fase 1, ~6 semanas)
7. **Recrutar 10-20 beta testers** (corredores com Garmin, comunidades de corrida)

---

*Documento criado em Março 2026 | PaceCoach v0.1*
