import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.database import init_db
from app.routers.whatsapp import router as whatsapp_router
from app.routers.test_chat import router as test_chat_router
from app.services.scheduler import send_weekly_plans, send_weekly_reports, send_nutrition_reminders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("PaceCoach starting up...")
    await init_db()
    logger.info("Database initialized")

    # Schedule weekly plan delivery (Monday 7:00 BRT = 10:00 UTC)
    scheduler.add_job(
        send_weekly_plans,
        CronTrigger(day_of_week="mon", hour=10, minute=0),
        id="weekly_plans",
        replace_existing=True,
    )

    # Schedule weekly report (Sunday 20:00 BRT = 23:00 UTC)
    scheduler.add_job(
        send_weekly_reports,
        CronTrigger(day_of_week="sun", hour=23, minute=0),
        id="weekly_reports",
        replace_existing=True,
    )

    # Nutrition reminders (BRT = UTC-3, so add 3 hours)
    nutrition_schedule = {
        "shot_matinal": {"hour": 9, "minute": 30},      # 06:30 BRT
        "cafe_da_manha": {"hour": 11, "minute": 0},     # 08:00 BRT
        "lanche_da_manha": {"hour": 13, "minute": 30},  # 10:30 BRT
        "almoco": {"hour": 15, "minute": 30},            # 12:30 BRT
        "hidratacao": {"hour": 17, "minute": 0},         # 14:00 BRT
        "lanche_da_tarde_1": {"hour": 18, "minute": 30}, # 15:30 BRT
        "lanche_da_tarde_2": {"hour": 20, "minute": 0},  # 17:00 BRT
        "jantar": {"hour": 23, "minute": 0},              # 20:00 BRT
        "shot_noturno": {"hour": 1, "minute": 0},         # 22:00 BRT (next day UTC)
    }
    for meal_key, time_config in nutrition_schedule.items():
        scheduler.add_job(
            send_nutrition_reminders,
            CronTrigger(hour=time_config["hour"], minute=time_config["minute"]),
            args=[meal_key],
            id=f"nutrition_{meal_key}",
            replace_existing=True,
        )
    logger.info(f"Nutrition reminders scheduled: {len(nutrition_schedule)} meals")

    scheduler.start()
    logger.info("Scheduler started")

    yield

    # Shutdown
    scheduler.shutdown()
    logger.info("PaceCoach shut down")


app = FastAPI(
    title="PaceCoach",
    description="Coach de corrida autônomo por IA via WhatsApp",
    version="0.1.0",
    lifespan=lifespan,
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Include routers
app.include_router(whatsapp_router)
app.include_router(test_chat_router)


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {
        "name": "PaceCoach",
        "version": "0.1.0",
        "description": "Coach de corrida autônomo por IA via WhatsApp",
        "endpoints": {
            "health": "/healthz",
            "whatsapp_webhook": "/webhook",
            "test_chat": "/api/chat",
            "vdot_calculator": "/api/vdot",
            "generate_plan": "/api/generate-plan",
            "user_profile": "/api/user/{phone}",
            "list_users": "/api/users",
            "docs": "/docs",
        },
    }
