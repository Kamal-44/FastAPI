from fastapi import FastAPI,Request,status
from .models import Base
from .database import engine, SessionLocal
from .routers import todos, auth, admin,users
# from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse


BASE_DIR=Path(__file__).parent.resolve()
app=FastAPI()

Base.metadata.create_all(bind= engine)

# templates= Jinja2Templates(directory=str(BASE_DIR/"templates"))

app.mount("/static",StaticFiles(directory=str(BASE_DIR/"static")), name="static")

@app.get("/")
def test(request:Request):
    return RedirectResponse(url="/todos/todo-page",status_code=status.HTTP_302_FOUND)

@app.get('/healthy')
def health_check():
    return {"status":"Healthy"}



app.include_router(todos.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(users.router)


