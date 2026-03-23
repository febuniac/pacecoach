# PaceCoach - Documentacao de Produto

## Seu tecnico de corrida autonomo via WhatsApp, 100% operado por IA

---

## 1. O que e o PaceCoach?

O PaceCoach e um **coach de corrida autonomo** que opera 100% via WhatsApp, sem nenhum humano na operacao. Ele combina:

- **Planilha inteligente** (como RUNNA) -- planos estruturados por objetivo e distancia
- **Dados do relogio** (como Garmin Coach) -- adaptacao baseada em metricas reais
- **Assessoria personalizada** (como um coach humano) -- conversa natural, ajustes por contexto de vida
- **Suporte nutricional** (novo) -- lembretes e acompanhamento alimentar

Tudo isso por uma fracao do preco de uma assessoria humana tradicional (R$300-600/mes).

### Proposta de Valor

> "Uma assessoria de corrida completa no seu WhatsApp -- que le seus dados do relogio, entende como voce esta se sentindo, adapta seu treino automaticamente, e ainda te ajuda com alimentacao. Disponivel 24/7 por R$49,90/mes."

---

## 2. Por que WhatsApp?

| Metrica | WhatsApp | App Proprio | Email |
|---------|----------|-------------|-------|
| Penetracao Brasil | 99% | Precisa download | 100% |
| Taxa de abertura | 98% | ~30% | 20% |
| Barreira de entrada | Zero | Alta (download + cadastro) | Baixa |
| Tipo de interacao | Conversa natural | Interface UI | Formal |
| Resposta media | Minutos | Horas | Horas/dias |

O corredor nao precisa baixar nada, criar conta, ou aprender uma interface nova. Ele simplesmente **conversa com o coach** como faria com um amigo ou treinador no WhatsApp.

---

## 3. Publico-Alvo

### 3.1 Persona Primaria: "O Corredor Dedicado"

| Atributo | Descricao |
|----------|-----------|
| **Idade** | 28-55 anos |
| **Perfil** | Corre 3-5x/semana, ja fez provas |
| **Dor** | Quer evoluir, nao sabe montar planilha, assessoria e cara |
| **Dispositivo** | Garmin (Forerunner, Venu) |
| **Motivacao** | Melhorar pace, PR em provas |
| **Preco** | R$29-79/mes |

### 3.2 Persona Secundaria: "O Iniciante Motivado"

| Atributo | Descricao |
|----------|-----------|
| **Idade** | 18-40 anos |
| **Perfil** | Sedentario ou casual, quer comecar |
| **Dor** | Nao sabe por onde comecar, medo de lesao |
| **Dispositivo** | Com ou sem Garmin |
| **Motivacao** | Saude, emagrecimento, primeira prova |
| **Preco** | R$19-39/mes |

### 3.3 Persona Terciaria: "O Maratonista Experiente"

| Atributo | Descricao |
|----------|-----------|
| **Idade** | 25-55 anos |
| **Perfil** | Ja fez maratonas, busca otimizacao |
| **Dor** | Quer periodizacao avancada, tapering preciso |
| **Dispositivo** | Garmin avancado (955, Fenix) |
| **Motivacao** | BQ, sub-3, PR |
| **Preco** | R$49-99/mes |

---

## 4. Funcionalidades

### 4.1 Onboarding Conversacional

O corredor adiciona o numero do PaceCoach no WhatsApp e inicia uma conversa. Em **5-10 mensagens**, o PaceCoach coleta tudo que precisa:

```
1. Boas-vindas + nome
2. Experiencia de corrida (tempo, km/semana)
3. Objetivo (distancia, pace, consistencia, prova)
4. Prova marcada (se aplicavel)
5. Disponibilidade (dias/semana, preferencias)
6. Melhor tempo recente -> calcula VDOT automaticamente
7. Usa Garmin? (conexao futura)
8. Saude/lesoes
9. Confirmacao do perfil
10. Primeiro plano semanal gerado!
```

**Diferencial:** O onboarding e 100% conversacional. O corredor fala naturalmente ("corro ha 2 anos, uns 25km por semana") e a IA extrai as informacoes automaticamente. Sem formularios, sem cliques.

### 4.2 Calculo de VDOT e Paces

A partir de um unico resultado de prova, o PaceCoach calcula:

- **VDOT** (indice de capacidade aerobia, sistema Jack Daniels)
- **5 paces de treino**: Easy, Marathon, Threshold, Interval, Repetition
- **Predicoes de prova**: tempos estimados para 5K, 10K, 21K, 42K

**Exemplo real:**
> Corredor informa: "Fiz 10km em 55 minutos"
> PaceCoach calcula: VDOT 35.2
> - Easy: 6:48-7:30/km
> - Marathon: 6:06/km (previsao maratona: ~4:17)
> - Threshold: 5:36/km
> - Interval: 5:12/km
> - Meia maratona prevista: ~2:03

### 4.3 Plano Semanal Personalizado

Enviado toda **segunda-feira** automaticamente via WhatsApp:

```
📋 Seu plano da semana - Semana 4/16 (Fase: Base)
📊 Volume alvo: 38 km | Foco: Base aerobia

Terca 🟢 Easy Run
  → 7 km | Z2 | Pace: 5:40-6:10/km | ~42 min

Quarta 🔴 Intervalos
  → 10 km total
  → Aquec: 2km facil
  → 5x 1000m @ 4:45/km (Z4) | Rec: 2min trote
  → Volta a calma: 2km facil

Quinta 🟢 Easy Run
  → 6 km | Z2 | Pace: 5:40-6:10/km | ~36 min

Sabado 🔵 Long Run
  → 14 km | Z2 | Pace: 5:50-6:20/km | ~85 min

Domingo 🟡 Recovery
  → 4 km | Z1 | Pace: 6:20-7:00/km | ~28 min

Boa semana de treinos! 💪
```

**Caracteristicas do plano:**
- **Periodizado em 5 fases**: Base -> Early Quality -> Transition Quality -> Final Quality -> Taper
- **Regra 80/20**: 80% do volume em corrida facil, 20% em qualidade
- **Semana de deload** a cada 4 semanas (reducao de 30%)
- **Progressao segura**: max 10% de aumento de volume por semana
- **Nunca 2 treinos de qualidade consecutivos**

### 4.4 Check-in Pos-Treino

Apos cada treino, o corredor conta como foi:

**Com Garmin (futuro):**
```
"Vi que voce completou os intervalos! 🎯
→ 10.2 km | 48 min | FC media: 162 bpm
→ Splits: 4:42, 4:45, 4:48, 4:50, 4:53

Os 3 primeiros intervalos ficaram otimos.
Como voce se sentiu? (1-10)"
```

**Sem Garmin:**
```
"E ai, como foi o treino de hoje? 🏃‍♂️
Me conta: conseguiu completar? Como se sentiu?"
```

O PaceCoach interpreta a resposta natural do corredor, registra PSE, detecta dores/lesoes, e adapta o plano se necessario.

### 4.5 Adaptacao Dinamica

O plano se ajusta automaticamente baseado em:

| Sinal | Acao |
|-------|------|
| PSE alta (8+) com pace baixo | Reduzir intensidade proxima sessao |
| Treinos nao completados | Ajustar volume semanal |
| Dor reportada | Pausar plano, sugerir profissional de saude |
| Melhora de performance | Recalcular VDOT e paces |
| Indicadores de overtraining | Protocolo de reducao automatico |

### 4.6 Deteccao de Overtraining

Monitoramento continuo via Garmin + check-ins:

| Indicador | Fonte | Alerta |
|-----------|-------|--------|
| HRV (RMSSD) | Garmin | Queda >10% na media 7d vs 30d |
| FC de repouso | Garmin | Aumento >5 bpm vs baseline |
| Sono | Garmin + check-in | <6h por 3+ noites |
| Body Battery | Garmin | <30 pela manha por 3+ dias |
| PSE vs performance | Check-in | PSE alta com pace abaixo |
| Humor/motivacao | Check-in | Relato de desmotivacao |
| Dor | Check-in | Persistente >3 dias |

**Acoes automaticas:**
- **Alerta amarelo** (2-3 indicadores): Reduz intensidade, sugere recovery
- **Alerta vermelho** (4+): Reduz volume 40-50%, cancela qualidade, sugere descanso
- **Protocolo de retorno**: Reintroducao gradual em 1-2 semanas

### 4.7 Tapering Pre-Prova

Reducao inteligente antes de provas baseada em Mujika & Padilla:

| Semanas antes | Volume | Intensidade | Frequencia |
|---------------|--------|-------------|------------|
| 3 semanas | -20-25% | Mantem | Mantem |
| 2 semanas | -40-50% | Mantem (leve reducao) | -1 sessao |
| 1 semana | -60-70% | 1-2 sessoes curtas | -2 sessoes |
| 2-3 dias | Descanso/trote | Strides curtos | Minimo |

### 4.8 Relatorio Semanal

Enviado todo **domingo a noite** automaticamente:

```
📊 Resumo da semana 4/16

✅ Treinos completados: 4/5
📏 Volume: 35.2 km (alvo: 38 km) -- 93%
😊 PSE media: 6.2/10

🎯 Proxima semana: Semana 5 -- continuando fase de Base

Bom descanso! 😴
```

### 4.9 Conversa Livre 24/7

Alem dos fluxos estruturados, o corredor pode perguntar qualquer coisa:

- "Posso correr com gripe?"
- "Qual a diferenca entre tempo run e threshold?"
- "Troquei meu treino de quinta pra sexta, pode ajustar?"
- "Meu joelho doi quando corro ladeira, o que faco?"
- "Me explica o que e VDOT"

A IA responde com conhecimento tecnico de ciencia do esporte, sempre priorizando saude e seguranca.

---

## 5. Modo Alimentacao (Novo - Roadmap)

### 5.1 Visao Geral

O Modo Alimentacao permite que o corredor envie seu plano alimentar (prescrito por nutricionista, por exemplo) e o PaceCoach cria **lembretes automaticos** personalizados.

### 5.2 Como Funciona

```
1. UPLOAD DO PLANO
   Corredor envia plano alimentar via WhatsApp:
   - Foto/scan do plano do nutricionista
   - PDF do plano
   - Texto digitado
   - Audio descrevendo o plano

2. PROCESSAMENTO
   A IA (Claude Vision) analisa o plano e extrai:
   - Refeicoes e horarios
   - Alimentos e quantidades
   - Regras especificas (pre-treino, pos-treino, etc.)
   - Suplementacao

3. LEMBRETES PERSONALIZADOS
   PaceCoach cria lembretes adaptados ao contexto:

   "🍳 Bom dia Felipe! Hora do cafe da manha.
   Seu plano pede: 2 ovos + 1 fatia de pao integral
   + 1 banana + cafe com leite.
   Hoje voce tem treino de intervalos as 18h,
   entao nao esquece de almocar bem! 💪"

   "🥤 Faltam 2h pro treino! Hora do lanche pre-treino.
   Sugestao do seu plano: 1 banana + 30g de granola."

   "🍗 Treino concluido! Hora da proteina.
   Seu plano pos-treino: shake de whey + 1 banana
   (consumir nos proximos 30min para otimizar
   recuperacao muscular)."

4. INTEGRACAO COM TREINO
   Os lembretes se adaptam ao plano de corrida:
   - Refeicao pre-treino: 2-3h antes do treino agendado
   - Hidratacao: lembretes ao longo do dia
   - Pos-treino: imediatamente apos deteccao de atividade
   - Dia de long run: orientacao de carboidrato extra
   - Dia de descanso: ajuste para menor gasto calorico
```

### 5.3 Funcionalidades do Modo Alimentacao

| Feature | Descricao | Plano |
|---------|-----------|-------|
| Upload de plano alimentar | Foto, PDF, texto ou audio | Free (1 plano) |
| Lembretes de refeicao | Notificacoes nos horarios certos | Free (3/dia) |
| Integracao treino-nutricao | Lembretes adaptados ao treino do dia | Pro |
| Acompanhamento de hidratacao | Lembretes de agua ao longo do dia | Pro |
| Pre/pos-treino automatico | Ajusta lembretes ao horario do treino | Pro |
| Atualizacao de plano | Re-upload e processamento | Free (1/mes), Pro (ilimitado) |
| Perguntas sobre alimentacao | "Posso comer X antes de correr?" | Free |

### 5.4 Exemplos de Lembretes Contextuais

**Dia de treino de intervalos:**
```
07:00 "🍳 Cafe da manha - dia de intervalos!
       Priorize carboidratos: pao integral, banana, aveia."

12:00 "🍚 Almoco - seu treino e as 18h.
       Refeicao completa com arroz/massa + proteina + salada.
       Evite alimentos muito gordurosos."

16:00 "🍌 Lanche pre-treino (2h antes do intervalos).
       Algo leve: banana + mel ou barrinha de cereal."

19:30 "🥤 Pos-treino! Recuperacao e fundamental.
       Whey + banana nos proximos 30min.
       Janta completa em 1-2h."
```

**Dia de long run (sabado):**
```
06:30 "🍞 Cafe da manha pre-long run!
       Coma 2-3h antes de sair.
       Priorize carboidratos de facil digestao.
       Hidrate bem desde agora."

09:00 "🏃 Durante o long run >90min:
       Considere gel ou rapadura a cada 45min.
       Agua a cada 20-30min."

12:00 "🍗 Pos-long run!
       Refeicao rica em carboidrato + proteina.
       Voce gastou bastante energia hoje - reponha!"
```

**Dia de descanso:**
```
12:00 "🥗 Dia de descanso - foco em recuperacao!
       Mantenha proteina adequada para reparacao muscular.
       Sem necessidade de carga extra de carboidrato."
```

---

## 6. Modelo de Negocio

### 6.1 Planos e Precos

| Feature | Free | Pro (R$49,90/mes) |
|---------|------|-------------------|
| Onboarding conversacional | ✅ | ✅ |
| Plano semanal basico | ✅ (3 dias/sem) | ✅ (ate 7 dias/sem) |
| VDOT e paces | ✅ | ✅ |
| Check-in pos-treino | ✅ (texto) | ✅ (texto + dados) |
| Conversa livre com IA | ✅ (5/dia) | ✅ (ilimitado) |
| Periodizacao completa (5 fases) | - | ✅ |
| Integracao Garmin | - | ✅ |
| Deteccao de overtraining | - | ✅ |
| Tapering pre-prova | - | ✅ |
| Relatorio semanal completo | - | ✅ |
| Modo Alimentacao basico | ✅ (1 plano, 3 lembretes/dia) | ✅ |
| Alimentacao integrada ao treino | - | ✅ |
| Adaptacao dinamica avancada | - | ✅ |

### 6.2 Metricas de Negocio (KPIs)

| KPI | Meta MVP | Meta 6 meses | Meta 12 meses |
|-----|----------|--------------|---------------|
| Usuarios ativos | 100 | 2.000 | 10.000 |
| Conversao Free -> Pro | 5% | 8% | 12% |
| Retencao Pro (30 dias) | 60% | 75% | 85% |
| MRR | R$2.500 | R$80.000 | R$600.000 |
| Churn mensal | <15% | <10% | <7% |
| NPS | >50 | >60 | >70 |
| Custo por usuario (AI) | R$2/mes | R$1.50/mes | R$1/mes |

### 6.3 Economia Unitaria (Pro User)

```
Receita/usuario/mes:     R$49,90
(-) Taxa Stripe (~3.5%):  R$1,75
(-) Custo Claude AI:      R$2,00 (estimado ~40 msgs/mes)
(-) Custo WhatsApp:        R$0,50 (conversas de utilidade)
(-) Infra (servidor):      R$0,30
= Margem bruta:           R$45,35 (~91%)
```

---

## 7. Jornada do Usuario Completa

### 7.1 Semana 0: Descoberta e Onboarding

```
Dia 1:
- Corredor descobre PaceCoach (Instagram, indicacao, evento de corrida)
- Adiciona numero no WhatsApp
- Completa onboarding em 5-10 mensagens (~3 minutos)
- Recebe primeiro plano semanal instantaneamente
- Reacao: "Nossa, ja tenho um plano! Foi rapido demais"

Dia 2-3:
- Faz primeiro treino seguindo o plano
- Conta pro PaceCoach como foi
- Recebe feedback e encorajamento
- Reacao: "E como ter um amigo treinador"
```

### 7.2 Semanas 1-4: Construcao de Habito

```
- Recebe plano toda segunda
- Faz check-in apos treinos
- Conversa casualmente ("posso correr no frio?")
- Ve progresso no relatorio semanal
- Se conecta ao Garmin (Pro)
- Envia plano alimentar do nutricionista
- Recebe lembretes de refeicao
- Reacao: "Ta me ajudando demais, ate na alimentacao"
```

### 7.3 Semanas 5-12: Evolucao

```
- Plano evolui pelas fases de periodizacao
- Treinos de qualidade aparecem gradualmente
- PaceCoach detecta melhora e atualiza paces
- Adapta quando corredor esta cansado/doente
- Lembretes nutricionais ajustados ao treino do dia
- Reacao: "Meu pace melhorou e eu nem percebi!"
```

### 7.4 Semanas 13-16+: Preparacao e Prova

```
- Tapering automatico comeca 3 semanas antes
- Orientacoes especificas pre-prova
- Alimentacao ajustada para carga de carboidrato
- Dia da prova: mensagem de motivacao
- Pos-prova: analise e novos objetivos
- Reacao: "Fiz meu PR! O taper fez toda a diferenca"
```

---

## 8. Diferenciais Competitivos

### 8.1 vs Assessoria Humana (R$300-600/mes)

| Aspecto | Assessoria Humana | PaceCoach |
|---------|-------------------|-----------|
| Preco | R$300-600/mes | R$49,90/mes |
| Disponibilidade | Horario comercial | 24/7 |
| Tempo de resposta | Horas/dias | Segundos |
| Personalizacao | Alta | Alta (+ dados) |
| Consistencia | Variavel (humor do coach) | Sempre consistente |
| Escala | 1 coach = ~30 alunos | Ilimitado |
| Uso de dados | Manual | Automatico (Garmin) |

### 8.2 vs RUNNA (app)

| Aspecto | RUNNA | PaceCoach |
|---------|-------|-----------|
| Interface | App proprio | WhatsApp (zero barreira) |
| Interacao | Formularios/cliques | Conversa natural |
| Adaptacao | Regras fixas | IA adaptativa |
| Suporte nutricional | Nao | Sim (lembretes) |
| Preco | ~$15/mes | R$49,90/mes (~$9) |

### 8.3 vs Garmin Coach (gratis no relogio)

| Aspecto | Garmin Coach | PaceCoach |
|---------|-------------|-----------|
| Personalizacao | Limitada (3 planos) | Ilimitada |
| Conversa | Nao | Sim (linguagem natural) |
| Adaptacao | Baseada em dados | Dados + contexto de vida |
| Explicacao | Minima | Detalhada e educativa |
| Suporte nutricional | Nao | Sim |
| Preco | Gratis | R$49,90/mes |

---

## 9. Roadmap

### Fase 1 - Foundation (Concluida ✅)

- [x] Arquitetura FastAPI + SQLite + Claude
- [x] Motor VDOT completo (Jack Daniels)
- [x] Gerador de planos periodizados (5 fases)
- [x] Onboarding conversacional
- [x] Integracao Claude com tool use
- [x] Webhook WhatsApp
- [x] Scheduler (planos semanais + relatorios)
- [x] Endpoints de teste

### Fase 2 - WhatsApp Live (Em andamento)

- [x] Configuracao WhatsApp Business API
- [x] Webhook verificado e funcionando
- [ ] Numero real registrado (eSIM em andamento)
- [ ] Teste end-to-end com usuario real
- [ ] Deploy permanente (Railway/Render/Fly.io)

### Fase 3 - Garmin Integration

- [ ] OAuth 2.0 com Garmin Health API
- [ ] Receber atividades automaticamente
- [ ] Parsing de metricas (FC, HRV, sono, Body Battery)
- [ ] Check-in automatico pos-treino com dados Garmin
- [ ] Deteccao de overtraining com metricas reais

### Fase 4 - Modo Alimentacao

- [ ] Upload de plano alimentar (foto/PDF/texto/audio)
- [ ] Parsing com Claude Vision
- [ ] Sistema de lembretes (APScheduler per-user)
- [ ] Integracao treino-nutricao
- [ ] Lembretes pre/pos-treino
- [ ] Acompanhamento de hidratacao

### Fase 5 - Monetizacao

- [ ] Integracao Stripe
- [ ] Plano Free vs Pro (feature gating)
- [ ] Webhook Stripe (assinatura/cancelamento)
- [ ] Pagina de checkout (link no WhatsApp)
- [ ] Trial de 7 dias do Pro

### Fase 6 - Escala e Growth

- [ ] Migracao para PostgreSQL
- [ ] Landing page institucional
- [ ] Programa de indicacao (corredor indica corredor)
- [ ] Integracao com Strava
- [ ] Suporte a audio (interpretacao de mensagens de voz)
- [ ] Dashboard web para o corredor ver historico
- [ ] Grupos de corrida (desafios entre amigos)
- [ ] Parcerias com provas de corrida

---

## 10. Riscos e Mitigacoes

| Risco | Impacto | Probabilidade | Mitigacao |
|-------|---------|---------------|-----------|
| Conselho medico errado da IA | Alto | Baixo | Disclaimers + regras rigorosas no prompt + parar ao detectar dor |
| Custo de API Claude escalar | Medio | Medio | Cache de respostas comuns, limites por plano, otimizar prompts |
| WhatsApp bloquear conta | Alto | Baixo | Seguir policies da Meta, opt-in explicito, botao de opt-out |
| Baixa retencao | Alto | Medio | Gamificacao, relatorios de progresso, comunidade |
| Concorrente com mais dados | Medio | Alto | Foco em UX conversacional e mercado BR |
| Dependencia de APIs terceiros | Medio | Baixo | Abstrair integracao, ter fallbacks |

---

## 11. Consideracoes Legais

- **LGPD**: Dados pessoais e de saude requerem consentimento explicito, possibilidade de exclusao, e transparencia sobre uso
- **Disclaimer medico**: PaceCoach nao substitui acompanhamento medico/nutricional. Disclaimer no onboarding e em situacoes de risco
- **Termos de uso**: Necessario antes do lancamento publico
- **Politica de privacidade**: Detalhando coleta, uso e armazenamento de dados
- **WhatsApp Business Policy**: Seguir todas as regras da Meta para messaging (opt-in, templates aprovados, etc.)
- **Responsabilidade nutricional**: PaceCoach gerencia lembretes baseados no plano do usuario, nao prescreve dietas

---

## 12. Metricas de Sucesso do MVP

| Metrica | Criterio de Sucesso |
|---------|---------------------|
| Onboarding completo | >70% dos que iniciam conversa |
| Primeiro plano gerado | >90% dos que completam onboarding |
| Check-in apos treino | >50% dos treinos |
| Retencao 7 dias | >60% |
| Retencao 30 dias | >40% |
| NPS | >50 |
| Satisfacao com IA | >4/5 estrelas |
| Bugs criticos | 0 |
