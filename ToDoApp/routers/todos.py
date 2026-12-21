from fastapi import APIRouter, Depends, status, HTTPException,Path
from sqlalchemy.orm import Session
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..models import Todos
from starlette import status
from .auth import get_current_user

router=APIRouter(
    prefix='/todo',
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



db_dependency=Annotated[Session, Depends(get_db)]

user_dependency= Annotated[dict,Depends(get_current_user)]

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

@router.post("/",status_code=status.HTTP_201_CREATED)
async def create_database(dbrequest:TodosRequest, db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail= "Not Authorized")
    new_element=Todos(**dbrequest.model_dump(),owner_id=user.get('id'))
    db.add(new_element)
    db.commit()
    return{
        "message": "Element added in database successfully"
    }

@router.put("/{db_id}",status_code=status.HTTP_204_NO_CONTENT)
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


@router.delete("/delete_db")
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