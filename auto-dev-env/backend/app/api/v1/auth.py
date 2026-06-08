from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.auth import hash_password, verify_password, create_access_token
from app.core.database import get_db
from app.models import Staff
from app.schemas.auth import LoginRequest, LoginResponse, StaffResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login endpoint — returns JWT access token"""
    stmt = select(Staff).where(Staff.email == request.email)
    result = await db.execute(stmt)
    staff = result.scalar_one_or_none()

    if not staff or not verify_password(request.password, staff.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not staff.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff account is inactive",
        )

    access_token = create_access_token(data={"sub": str(staff.id)})
    return LoginResponse(access_token=access_token)


@router.get("/me", response_model=StaffResponse)
async def get_current_user(
    token: str = Depends(get_db),
    db: AsyncSession = Depends(get_db),
):
    """Get current authenticated staff user — requires valid JWT"""
    from app.core.auth import verify_token

    payload = verify_token(token)
    staff_id = payload.get("sub")

    if not staff_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    stmt = select(Staff).where(Staff.id == staff_id)
    result = await db.execute(stmt)
    staff = result.scalar_one_or_none()

    if not staff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Staff not found",
        )

    return staff
