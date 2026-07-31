from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware 
from app.database.db import create_db_and_tables
from app.auth.router import router as auth_router
from app.auth.create_child import router as create_child_router  # import create_child router
from app.firebase_module import initialize_firebase
import logging
logging.basicConfig(level=logging.DEBUG)

#---------------------------------------------------------------------------------------
#MODULE 4
from app.mltc_engine.router import router as mltc_router
from app.mltc_engine.ws import router as ws_router




#--------------------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs on application startup
    print("Application Startup: Creating database tables...")
    await create_db_and_tables()

    # Initialize Firebase once at startup
    print("Initializing Firebase...")
    initialize_firebase()
    print("Firebase initialized successfully.")

    yield

    # Runs on application shutdown
    print("Application Shutdown")


# 1️⃣ Create FastAPI app instance
app = FastAPI(
    title="FastAPI Firebase Auth App",
    lifespan=lifespan,
    version="0.1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2️⃣ Include the routers **after app is created**
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(create_child_router, prefix="/auth", tags=["Authentication"])  
app.include_router(mltc_router)     # MODULE 4
app.include_router(ws_router)       # MODULE 4

@app.get("/", tags=["Root"])
async def root():
    return {"message": "FastAPI Auth Service Running"}
