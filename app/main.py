from fastapi import FastAPI
from app.db.database import create_tables
from contextlib import asynccontextmanager
from app.routers.auth_routes import router as AuthRoutes
from app.routers.rag_routes import router as RagRoutes

@asynccontextmanager
async def lifespan(app:FastAPI):
    await create_tables() 
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(AuthRoutes)
app.include_router(RagRoutes)