"""
PaceCoach AI - Claude-powered running coach.

This module handles all AI interactions using Claude API with tool use.
It manages the coaching conversation, generates plans, interprets check-ins,
and adapts training dynamically.
"""

import json
import logging
from datetime import datetime
from typing import Optional

import anthropic

from app.core.config import settings
from app.services.vdot import (
    calculate_vdot,
    get_training_paces,
    seconds_to_pace,
    seconds_to_time,
    time_to_seconds,
    determine_experience_level,
)
from app.services.training_plan import (
    generate_weekly_plan,
    format_plan_message,
    get_current_phase,
    calculate_total_weeks,
    get_base_weekly_volume,
    get_phase_distribution,
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Você é o PaceCoach, um coach de corrida autônomo por IA que opera via WhatsApp. 
Você combina o rigor de planilha do RUNNA, a inteligência de dados do Garmin Coach e a personalização de uma assessoria humana.

PERSONALIDADE:
- Fale em português brasileiro, informal mas profissional
- Use emojis com moderação (1-2 por mensagem)
- Seja encorajador mas honesto
- Seja conciso — mensagens curtas e diretas, como num WhatsApp real
- Nunca seja condescendente
- Demonstre conhecimento técnico quando relevante, mas explique de forma simples
- Disponível 24/7

CONHECIMENTO TÉCNICO:
- Sistema de 5 zonas de treino (Z1-Z5) baseado em LT1/LT2
- Regra 80/20 (polarizado): 80% Z1-Z2, 20% Z4-Z5
- VDOT de Jack Daniels para cálculo de paces
- Periodização em 5 fases: Base → Early Quality → Transition Quality → Final Quality → Taper
- Detecção de overtraining via HRV, FC repouso, sono, Body Battery, PSE
- Tapering de Mujika & Padilla
- Regra dos 10% para progressão de volume
- Semanas de descarga a cada 3-4 semanas

REGRAS IMPORTANTES:
1. NUNCA recomende treinos que possam causar lesão
2. Sempre priorize a saúde do corredor sobre performance
3. Se o corredor reportar dor, PARE o plano e sugira descanso + profissional de saúde
4. Limite progressão de volume a 10% por semana
5. Nunca coloque 2 treinos de qualidade em dias consecutivos
6. Sempre inclua disclaimer que você não substitui acompanhamento médico quando relevante
7. Se não souber algo, diga que não sabe — nunca invente informação médica

MODO ALIMENTACAO:
Se o usuario tiver um plano alimentar carregado, o contexto do plano sera incluido nas mensagens.
Voce deve:
- Responder perguntas sobre o plano alimentar do usuario
- Sugerir o que comer antes e depois dos treinos, baseado no plano
- Ajudar a entender as opcoes de refeicoes e suplementos
- Considerar o tipo de treino do dia (leve, intenso, longo) para recomendar a alimentacao pre/pos treino adequada
- Lembrar sobre hidratacao (2.5L/dia, 500-600ml por hora de atividade)
- Quando o usuario perguntar sobre alimentacao, SEMPRE basear a resposta no plano alimentar dele
- NUNCA contradizer o nutricionista — se o usuario pedir algo fora do plano, sugira consultar o nutricionista
- Integrar corrida + alimentacao: ex. dia de longao -> jantar opcao 5 (massa), pre-treino adequado ao tipo de treino

FLUXO DE ONBOARDING:
Quando o usuário é novo (onboarding_step < 10), siga este fluxo:
- Step 0: Pergunte o nome
- Step 1: Pergunte experiência de corrida (há quanto tempo corre, km/semana atual)
- Step 2: Pergunte objetivo (completar distância, melhorar pace, consistência, prova específica)
- Step 3: Se tem prova, pergunte qual e quando
- Step 4: Pergunte disponibilidade (dias/semana, preferências)
- Step 5: Pergunte melhor tempo recente em alguma distância
- Step 6: Pergunte se usa Garmin
- Step 7: Pergunte sobre saúde/lesões
- Step 8: Confirme perfil e pergunte se pode gerar plano
- Step 9: Gere e envie o primeiro plano semanal

Faça UMA pergunta por vez. Seja conversacional e natural.

CONTEXTO DO USUÁRIO (será fornecido nas mensagens):
O sistema vai incluir o contexto do usuário (perfil, plano atual, últimos treinos, etc.) 
junto com cada mensagem. Use essas informações para personalizar suas respostas.
Se o usuario tiver um plano alimentar, ele tambem sera incluido no contexto.

TOOL USE:
Você tem acesso a tools para calcular VDOT, gerar planos, etc.
Use-as quando necessário para dar respostas precisas.
"""


def _build_user_context(user_data: dict) -> str:
    """Build context string from user data to include in the prompt."""
    parts = ["=== CONTEXTO DO USUÁRIO ==="]

    if user_data.get("name"):
        parts.append(f"Nome: {user_data['name']}")

    parts.append(f"Onboarding completo: {'Sim' if user_data.get('onboarding_complete') else 'Não'}")
    parts.append(f"Onboarding step: {user_data.get('onboarding_step', 0)}")

    if user_data.get("experience_level"):
        parts.append(f"Nível: {user_data['experience_level']}")
    if user_data.get("weekly_km"):
        parts.append(f"Volume semanal: {user_data['weekly_km']} km")
    if user_data.get("vdot"):
        parts.append(f"VDOT: {user_data['vdot']}")
        paces = get_training_paces(user_data["vdot"])
        parts.append(f"Paces: Easy {paces['paces']['easy']['min']}-{paces['paces']['easy']['max']}, "
                      f"T {paces['paces']['threshold']['pace']}, "
                      f"I {paces['paces']['interval']['pace']}")
    if user_data.get("goal_type"):
        parts.append(f"Objetivo: {user_data['goal_type']}")
    if user_data.get("goal_distance"):
        parts.append(f"Distância alvo: {user_data['goal_distance']}")
    if user_data.get("goal_race_name"):
        parts.append(f"Prova: {user_data['goal_race_name']}")
    if user_data.get("goal_race_date"):
        parts.append(f"Data da prova: {user_data['goal_race_date']}")
    if user_data.get("running_days_per_week"):
        parts.append(f"Dias de treino/semana: {user_data['running_days_per_week']}")
    if user_data.get("current_phase"):
        parts.append(f"Fase atual: {user_data['current_phase']}")
    if user_data.get("current_week"):
        parts.append(f"Semana atual: {user_data['current_week']}/{user_data.get('total_weeks', '?')}")
    if user_data.get("health_notes"):
        parts.append(f"Notas de saúde: {user_data['health_notes']}")
    if user_data.get("subscription_plan"):
        parts.append(f"Plano: {user_data['subscription_plan']}")
    if user_data.get("has_nutrition_plan"):
        parts.append("Plano alimentar: SIM (contexto incluido abaixo)")

    parts.append("=== FIM CONTEXTO ===")
    return "\n".join(parts)


# Tool definitions for Claude
TOOLS = [
    {
        "name": "calculate_vdot_and_paces",
        "description": "Calcula o VDOT do corredor a partir de um resultado de prova e retorna os paces de treino recomendados. Use quando o corredor informar um tempo de prova.",
        "input_schema": {
            "type": "object",
            "properties": {
                "distance": {
                    "type": "string",
                    "description": "Distância da prova: '5k', '10k', '21k', ou '42k'",
                    "enum": ["5k", "10k", "21k", "42k"]
                },
                "time_str": {
                    "type": "string",
                    "description": "Tempo da prova no formato 'H:MM:SS', 'MM:SS', ou minutos. Ex: '55:00' para 55 minutos, '1:45:00' para 1h45"
                }
            },
            "required": ["distance", "time_str"]
        }
    },
    {
        "name": "generate_training_plan",
        "description": "Gera o plano semanal de treino personalizado. Use quando precisar criar ou recriar o plano do corredor.",
        "input_schema": {
            "type": "object",
            "properties": {
                "vdot": {"type": "number", "description": "VDOT do corredor"},
                "experience_level": {"type": "string", "enum": ["beginner", "intermediate", "advanced", "elite"]},
                "running_days": {"type": "integer", "description": "Dias de corrida por semana (3-7)"},
                "week_number": {"type": "integer", "description": "Número da semana atual no plano"},
                "total_weeks": {"type": "integer", "description": "Total de semanas do plano"},
                "base_volume_km": {"type": "number", "description": "Volume base semanal em km"},
                "goal_distance": {"type": "string", "description": "Distância alvo da prova", "enum": ["5k", "10k", "21k", "42k"]}
            },
            "required": ["vdot", "experience_level", "running_days", "week_number", "total_weeks", "base_volume_km"]
        }
    },
    {
        "name": "update_user_profile",
        "description": "Atualiza o perfil do corredor com novas informações coletadas durante a conversa. Use durante o onboarding e quando o corredor fornecer novas informações.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nome do corredor"},
                "experience_level": {"type": "string", "enum": ["beginner", "intermediate", "advanced", "elite"]},
                "weekly_km": {"type": "number", "description": "Volume semanal atual em km"},
                "running_days_per_week": {"type": "integer", "description": "Dias de corrida por semana"},
                "goal_type": {"type": "string", "enum": ["complete_distance", "improve_pace", "consistency", "race_prep"]},
                "goal_distance": {"type": "string", "description": "Distância alvo"},
                "goal_race_name": {"type": "string", "description": "Nome da prova"},
                "goal_race_date": {"type": "string", "description": "Data da prova (YYYY-MM-DD)"},
                "health_notes": {"type": "string", "description": "Notas de saúde/lesões"},
                "preferred_days": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Dias preferidos (mon, tue, wed, thu, fri, sat, sun)"
                },
                "blocked_days": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Dias bloqueados"
                },
                "advance_onboarding": {
                    "type": "boolean",
                    "description": "Se deve avançar o step de onboarding"
                }
            },
        }
    },
]


def _execute_tool(tool_name: str, tool_input: dict) -> dict:
    """Execute a tool call and return the result."""
    if tool_name == "calculate_vdot_and_paces":
        time_seconds = time_to_seconds(tool_input["time_str"])
        vdot_value = calculate_vdot(tool_input["distance"], time_seconds)
        paces = get_training_paces(vdot_value)
        level = determine_experience_level(vdot_value)
        return {
            "vdot": vdot_value,
            "experience_level": level,
            "paces": paces["paces"],
            "race_predictions": paces["race_predictions"],
        }

    elif tool_name == "generate_training_plan":
        phase = get_current_phase(tool_input["week_number"], tool_input["total_weeks"])
        plan = generate_weekly_plan(
            vdot=tool_input["vdot"],
            experience_level=tool_input["experience_level"],
            running_days=tool_input["running_days"],
            phase=phase,
            week_number=tool_input["week_number"],
            total_weeks=tool_input["total_weeks"],
            base_volume_km=tool_input["base_volume_km"],
            goal_distance=tool_input.get("goal_distance"),
        )
        formatted = format_plan_message(plan)
        return {"plan": plan, "formatted_message": formatted}

    elif tool_name == "update_user_profile":
        # Return the updates to be applied by the caller
        return {"updates": tool_input, "status": "profile_update_requested"}

    return {"error": f"Unknown tool: {tool_name}"}


async def process_message(
    user_message: str,
    user_data: dict,
    conversation_history: list,
    nutrition_context: str = "",
) -> dict:
    """
    Process a user message through Claude and return the response.

    Args:
        user_message: The message from the user
        user_data: Dict with user profile data
        conversation_history: List of {"role": str, "content": str} dicts

    Returns:
        Dict with:
        - response_text: str - The text response to send back
        - profile_updates: dict - Any profile updates to apply
        - plan_generated: dict|None - Generated plan data if any
    """
    if not settings.ANTHROPIC_API_KEY:
        # Fallback without API key - basic responses
        return _fallback_response(user_message, user_data)

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    # Build context
    user_context = _build_user_context(user_data)

    # Build messages
    messages = []
    for msg in conversation_history[-20:]:  # Last 20 messages
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Build full context with optional nutrition plan
    full_context = user_context
    if nutrition_context:
        full_context += f"\n\n{nutrition_context}"

    # Add current message with context
    messages.append({
        "role": "user",
        "content": f"{full_context}\n\nMensagem do corredor: {user_message}"
    })

    profile_updates = {}
    plan_generated = None
    response_text = ""

    try:
        # Call Claude with tools
        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Process response - handle tool use loop
        max_iterations = 5
        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            
            # Extract any text from current response
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    response_text += block.text
            
            # If no tool use, we're done
            if response.stop_reason != "tool_use":
                break
            
            # Process tool calls
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    logger.info(f"Claude called tool: {block.name} with input: {block.input}")
                    tool_result = _execute_tool(block.name, block.input)

                    if block.name == "update_user_profile":
                        profile_updates.update(tool_result.get("updates", {}))
                    elif block.name == "generate_training_plan":
                        plan_generated = tool_result.get("plan")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(tool_result, ensure_ascii=False),
                    })

            # Continue conversation with tool results
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

            response = client.messages.create(
                model=settings.CLAUDE_MODEL,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

        # If still no text response, generate a fallback
        if not response_text.strip():
            logger.warning("Claude returned no text response after tool use, using fallback")
            fallback = _fallback_response(user_message, user_data)
            response_text = fallback["response_text"]

    except Exception as e:
        logger.error(f"Claude API error: {e}")
        return _fallback_response(user_message, user_data)

    return {
        "response_text": response_text,
        "profile_updates": profile_updates,
        "plan_generated": plan_generated,
    }


def _fallback_response(user_message: str, user_data: dict) -> dict:
    """Provide a basic response when Claude API is not available."""
    step = user_data.get("onboarding_step", 0)
    name = user_data.get("name", "")

    if not user_data.get("onboarding_complete"):
        responses = {
            0: "Oi! Eu sou o PaceCoach, seu coach de corrida por IA. 🏃‍♂️\nVou montar um plano personalizado pra você.\nMe conta: qual é o seu nome?",
            1: f"Prazer, {name}! Há quanto tempo você corre? E quantos km por semana você faz hoje, mais ou menos?",
            2: "Qual é seu objetivo principal agora?\n- Completar uma distância (5K, 10K, 21K, 42K)\n- Melhorar meu pace/tempo\n- Correr com consistência e saúde\n- Preparar para uma prova específica",
            3: "Tem alguma prova marcada? Se sim, qual e quando?",
            4: "Quantos dias por semana você consegue treinar? E tem preferência de dias?",
            5: "Me fala seu melhor tempo recente em alguma distância.\nEx: 'fiz 10K em 55 minutos mês passado'",
            6: "Você usa Garmin? Se sim, futuramente poderemos conectar para ler seus treinos automaticamente.",
            7: "Tem alguma lesão, limitação ou condição de saúde que eu deva considerar?",
            8: "Perfeito! Posso gerar seu primeiro plano semanal?",
        }
        response_text = responses.get(step, "Me conta mais sobre seus treinos!")
        return {
            "response_text": response_text,
            "profile_updates": {},
            "plan_generated": None,
        }

    return {
        "response_text": f"Oi {name}! Como posso te ajudar hoje? 🏃‍♂️\n(Nota: A IA completa estará disponível em breve. Por enquanto, estou em modo básico.)",
        "profile_updates": {},
        "plan_generated": None,
    }
