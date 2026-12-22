from fastapi import APIRouter, Depends, status, HTTPException,Path, Request, status
from sqlalchemy.orm import Session
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..models import Todos
from starlette import status
from .auth import get_current_user
from starlette.responses import RedirectResponse
from fastapi.templating import Jinja2Templates



templates=Jinja2Templates(directory="ToDoApp/templates")

router=APIRouter(
    prefix='/todos',
    tags=['todos']
)


class TodosRequest(BaseModel):
    title: str
    description: str
    priority: int
    complete: bool=Field(default=False)


'''
{
  "title": "Get Haircut",
  "description": "itching due to hairs",
  "priority": 5,
  "complete": false
}
'''



def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

def redirect_to_login():
    redirect_response= RedirectResponse(url="/auth/login-page",status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key="access_token")
    return redirect_response



db_dependency=Annotated[Session, Depends(get_db)]

user_dependency= Annotated[dict,Depends(get_current_user)]


#Pages
@router.get("/todo-page")
async def render_todo_page(request:Request,db:db_dependency):
    try:
        user= get_current_user(request.cookies.get('access_token'))

        if user is None:
            return redirect_to_login()

        todos=db.query(Todos).filter(Todos.owner_id==user.get('id')).all()
        return templates.TemplateResponse(request=request,context={"todos":todos,"user":user},name="todo.html")
    except Exception as e:
        print(e)
        return redirect_to_login()


@router.get("/add-todo-page")
async def render_add_todo_page(request:Request):
    try:
        user= get_current_user(request.cookies.get('access_token'))

        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse(request=request,name="add-todo.html", context={"user":user})

    except Exception as e:
        print(e)
        return redirect_to_login()

@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request:Request,todo_id:int, db:db_dependency):
    try:
        user= get_current_user(request.cookies.get('access_token'))

        if user is None:
            return redirect_to_login()
        todo=db.query(Todos).filter(Todos.id==todo_id).filter(Todos.owner_id==user.get('id')).first()

        return templates.TemplateResponse(request=request,name="edit-todo.html", context={"todo":todo,"user":user})

    except Exception as e:
        print(e)
        return redirect_to_login()




### Endpoints
@router.get("/readall",status_code=status.HTTP_200_OK)
async def read_all_database(db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail= "Not Authorized")

    return db.query(Todos).filter(Todos.owner_id==user.get('id')).all()


@router.get("/{database_id}",status_code=status.HTTP_200_OK)
async def read_by_id(db:db_dependency, user:user_dependency,database_id:int=Path(ge=0)):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")
    return db.query(Todos).filter(Todos.id == database_id).filter(Todos.owner_id==user.get('id')).first()

@router.post("/todo",status_code=status.HTTP_201_CREATED)
async def create_database(dbrequest:TodosRequest, db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail= "Not Authorized")
    new_element=Todos(**dbrequest.model_dump(),owner_id=user.get('id'))
    db.add(new_element)
    db.commit()
    return{
        "message": "Element added in database successfully"
    }

@router.put("/todo/{db_id}",status_code=status.HTTP_204_NO_CONTENT)
async def update_database(dbrequest:TodosRequest, db:db_dependency,user:user_dependency,db_id:int):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")
    update_element=db.query(Todos).filter(Todos.id == db_id).filter(Todos.owner_id==user.get('id')).first()
    if update_element is None:
        raise HTTPException(status_code=404, detail="element not found")
    if dbrequest.title:
        update_element.title=dbrequest.title
    if dbrequest.description:
        update_element.description=dbrequest.description
    if dbrequest.priority:
        update_element.priority=dbrequest.priority
    if dbrequest.complete:
        update_element.complete= dbrequest.complete
    db.commit()
    return {
        "message": "Element updated in database successfully"
    }


@router.delete("/todo/{id}")
async def delete_database(id:int, db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")
    todo_model=db.query(Todos).filter(Todos.id == id).filter(Todos.owner_id==user.get('id')).first()
    if todo_model is None:
        raise HTTPException(status_code=404,detail="Element not found")
    id=todo_model.id
    db.query(Todos).filter(Todos.id == id).filter(Todos.owner_id==user.get('id')).delete()
    db.commit()
    return {
        "message": f"Element with id {id} deleted in database successfully"
    }