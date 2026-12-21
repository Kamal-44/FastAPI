from fastapi import APIRouter, Depends, status, HTTPException,Path,Request
from sqlalchemy.orm import Session
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..models import Users
from starlette import status
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import timedelta,datetime,timezone
from fastapi.templating import Jinja2Templates


router=APIRouter(
    prefix='/auth',
    tags=['Auth']
)


class CreateUserRequest(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    password:str
    role:str
    is_active: bool
    phone_number:str


class Token(BaseModel):
    access_token:str
    token_type:str

"""
{
  "email": "kmittal@yahoo.com",
  "username": "kmittal",
  "firstname": "Kamal",
  "lastname": "Mittal",
  "password": "Test123",
  "role": "Admin",
  "is_active": true,
  "phone_number":9900990099
}
"""



def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

templates= Jinja2Templates(directory="ToDoApp/templates")
oauth2_bearer=OAuth2PasswordBearer(tokenUrl='/auth/token')

def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username=payload.get('sub')
        user_id=payload.get('id')
        user_role=payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=401, detail="Not Authorized")
        return {'username':username,'id':user_id,'role':user_role}
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Not Authorized because of {e}")



db_dependency=Annotated[Session, Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]
bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')


SECRET_KEY="804b3099c82da52dbc088753dd513803dae3d5f93ffea3f2798e75c613a17558"
ALGORITHM="HS256"



def create_access_token(user_id:int,username:str,user_role:str,expiredelta:timedelta):
    encode={'sub':username,'id':user_id,'role':user_role}
    expire=datetime.now(timezone.utc)+expiredelta
    encode.update({'exp':expire})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)





def authenticate_user(username:str,password:str,db:db_dependency):
    user=db.query(Users).filter(Users.username==username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    return user


#### Pages ####

@router.get("/login-page")
def render_login_page(request:Request):
    return templates.TemplateResponse(request,"login.html")

@router.get("/register-page")
def render_register_page(request:Request):
    return templates.TemplateResponse(request,"register.html")



@router.post("/")
async def create_user(createuserrequest:CreateUserRequest,db:db_dependency):
    create_user_mode=Users(
        email=createuserrequest.email,
        username=createuserrequest.username,
        firstname=createuserrequest.firstname,
        lastname=createuserrequest.lastname,
        role=createuserrequest.role,
        hashed_password=bcrypt_context.hash(createuserrequest.password),
        is_active=createuserrequest.is_active
    )

    db.add(create_user_mode)
    db.commit()




@router.post('/token',response_model=Token)
async def login_for_access_token(form_data:Annotated[OAuth2PasswordRequestForm,Depends()], db:db_dependency):

    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=401,
                            detail="Could not validate user")
    token=create_access_token(user.id,user.username,user.role,timedelta(minutes=30))
    return {
        "access_token": token,
        "token_type":"bearer"
    }



