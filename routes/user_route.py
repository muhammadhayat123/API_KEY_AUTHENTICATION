from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from config.db import get_db
from models.user_model import User as Users
from validations.validation import UserCreate, LoginUser
from utils.util_helper import create_access_token, verify_password, hash_password, verify_api_key

user_route = APIRouter()


@user_route.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):

    try:
        hashed_password = hash_password(user.password)

        new_user = Users(
            username=user.username,
            email=user.email,
            password=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        db_user = db.query(Users).filter(Users.email == new_user.email).first()

        token = create_access_token(
            data={
                "email": new_user.email,
                "username": new_user.username,
                "user_id": db_user.id
            }
        )

        return {
            "data": {
                "id": new_user.id,
                "username": new_user.username,
                "email": new_user.email,
                "token": token
            },
            "message": "User registered successfully",
            "status": "success"
        }

    except Exception as e:
        db.rollback()
        print(e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )




@user_route.post("/login", status_code=status.HTTP_200_OK, dependencies=(Depends(verify_api_key),))
def login_user(user: LoginUser, db: Session = Depends(get_db)):
    
    db_user = db.query(Users).filter(Users.email == user.email).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if not verify_password(user.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password"
        )           

    token = create_access_token(data={"email": db_user.email, "username": db_user.username, "user_id": db_user.id})

    return {
        "data": {
            "name": db_user.username,
            "email": db_user.email,
            "token": token
        },
        "message": "User logged in successfully",
        "status": "success"
    }