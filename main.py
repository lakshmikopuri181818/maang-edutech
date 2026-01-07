from fastapi import FastAPI
from utilities.database import Base,engine
from routers import user_auth
app=FastAPI()
Base.metadata.create_all(bind=engine)
app.include_router(user_auth.router)