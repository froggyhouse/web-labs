from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.api.deps import get_user_service, get_current_user
from app.core.security import create_access_token
from app.schemas.auth import Token, UserRegister, UserProfile
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserProfile, status_code=201)
def register(data: UserRegister, service: UserService = Depends(get_user_service)):
    return service.register(data)

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), service: UserService = Depends(get_user_service)):
    user = service.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": create_access_token(subject=user.email), "token_type": "bearer"}

@router.get("/me", response_model=UserProfile)
def me(current_user=Depends(get_current_user)):
    return current_user