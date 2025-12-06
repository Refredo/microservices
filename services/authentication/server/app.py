from fastapi import FastAPI
from server.routers.auth_router import auth_router
from server.routers.user_router import user_router
from server.routers.group_router import group_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(group_router)


@app.get("/")
async def root():
    return {"message": "Weclome to the task-app Authentication service"}
