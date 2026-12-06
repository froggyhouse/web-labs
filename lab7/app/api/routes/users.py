from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_user_service
from app.schemas.user import UserCreate, UserResponse, UserUpdate, UserUpdateWithVersion
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("", response_model=list[UserResponse])
def list_users(service: UserService = Depends(get_user_service)):
    return service.list_users()

@router.get("/demo/n-plus-1")
def demo_n_plus_1(service: UserService = Depends(get_user_service)):
    try:
        users = service.list_with_posts_bad()
        return [{"id": u.id, "name": u.name, "posts": [p.title for p in u.posts]} for u in users]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"N+1 blocked by lazy='raise': {str(e)}")

@router.get("/demo/optimized")
def demo_optimized(service: UserService = Depends(get_user_service)):
    users = service.list_with_posts_good()
    return [{"id": u.id, "name": u.name, "posts": [p.title for p in u.posts]} for u in users]

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, service: UserService = Depends(get_user_service)):
    return service.get_user(user_id)

@router.post("", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, service: UserService = Depends(get_user_service)):
    return service.create_user(data)

@router.put("/{user_id}/optimistic", response_model=UserResponse)
def update_user_optimistic(user_id: int, data: UserUpdateWithVersion, service: UserService = Depends(get_user_service)):
    return service.update_user_with_version(user_id, data, data.version)

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, service: UserService = Depends(get_user_service)):
    return service.update_user(user_id, data)

@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, service: UserService = Depends(get_user_service)):
    service.delete_user(user_id)
    return None