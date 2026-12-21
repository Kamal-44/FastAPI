from warnings import deprecated

from fastapi import APIRouter, Depends, status, HTTPException,Path
from sqlalchemy.orm import Session
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..models import Users
from starlette import status
from .auth import get_current_user, bcrypt_context
from passlib.context import CryptContext

router=APIRouter(
    prefix='/user',
    tags=['Users']
)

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
bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
user_dependency= Annotated[dict,Depends(get_current_user)]

@router.get("/get_user",status_code=status.HTTP_200_OK)
def get_user(db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")
    return db.query(Users).filter(Users.id==user.get('id')).all()

@router.put("/change_password",status_code=status.HTTP_200_OK)
def update_password(db:db_dependency,user:user_dependency,new_password:str,old_password:str):
    if not user:
        raise HTTPException(status_code=401, detail="Not Authorized")
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()
    if not bcrypt_context.verify(old_password,user_model.hashed_password):
        raise HTTPException(status_code=403, detail="old password not matching")
    user_model.hashed_password=bcrypt_context.hash(new_password)
    db.add(user_model)  # important line to understand
    db.commit()
    return {
        'message':"password updated successfully"
    }

@router.put("/update_phonenumber")
async def update_user_phonenumber(phone_number:str,db:db_dependency,user:user_dependency):
    if not user:
        raise HTTPException(status_code=401, detail= "Not Authorized")
    user_model=db.query(Users).filter(Users.id==user.get("id")).first()
    if not user_model:
        raise HTTPException(status_code=402, detail="user not found")

    user_model.phone_number= phone_number

    db.commit()
