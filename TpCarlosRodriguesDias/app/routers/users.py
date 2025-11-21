from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.dependencies.deps import get_db, get_current_active_user, get_current_admin_user
from app.schemas.user import UserResponse, UserUpdate, UserCreate
from app.services.user_service import get_users, get_user, update_user, create_user, delete_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
def read_users_me(current_user = Depends(get_current_active_user)):
    """Get current user info"""
    return current_user

@router.get("/", response_model=List[UserResponse])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(get_current_admin_user),
):
    """List all users (admin only)"""
    return get_users(db, skip=skip, limit=limit)

@router.post("/", response_model=UserResponse)
def create_user_endpoint(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Create a new user (admin only)"""
    return create_user(db, user_in)

@router.get("/{user_id}", response_model=UserResponse)
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Get a specific user (admin only)"""
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user_endpoint(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Update a user (admin only)"""
    user = update_user(db, user_id, user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.delete("/{user_id}")
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user),
):
    """Delete a user (admin only)"""
    success = delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
