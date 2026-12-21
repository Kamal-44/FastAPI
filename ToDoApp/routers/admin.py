from encodings.utf_16 import encode

from fastapi import APIRouter, Depends, status, HTTPException,Path
from sqlalchemy.orm import Session
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..models import Users, Todos
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from datetime import timedelta,datetime,timezone
from .auth import get_current_user


router=APIRouter(prefix='/admin',
                 tags=['Admin'])

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()



db_dependency=Annotated[Session, Depends(get_db)]
user_dependency= Annotated[dict,Depends(get_current_user)]

SECRET_KEY="804b3099c82da52dbc088753dd513803dae3d5f93ffea3f2798e75c613a17558"
ALGORITHM="HS256"

@router.post('/read_all')
def read_all(db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail= "Not Authorized")

    if user.get('role').casefold()!='admin':
        raise HTTPException(status_code=401, detail="Not Authorized")


    return {
        "message":"inside read all for ad(min ",
        "All Todos":db.query(Todos).all()
    }


@router.post('/delete/{todo_id}')
def delete_todo(db:db_dependency,user:user_dependency,todo_id:int=Path(gt=0)):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")

    if user.get('role').casefold() != 'admin':
        raise HTTPException(status_code=401, detail="Not Authorized")

    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()


    return {
        "message":"Model deleted successfully "
    }