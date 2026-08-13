"""
Authentication API endpoints.
Handles user registration, login, logout, and user management.
"""

import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status, Header
from sqlalchemy.orm import Session

from app.models.database import User, UserRole, UserStatus, get_db
from app.models.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    LoginResponse,
    TokenData,
    UserApprovalRequest,
    UserListResponse
)
from app.services.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    generate_user_id,
    validate_password_strength,
    validate_email
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ============================================================================
# DEPENDENCY: Get Current User
# ============================================================================

def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    Raises:
        HTTPException: 401 if token is invalid or user not found
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract token from "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication scheme",
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header",
        )
    
    # Decode token
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    # Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    return user


def get_current_active_recruiter(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure current user is an approved recruiter.
    
    Raises:
        HTTPException: 403 if not a recruiter or not approved
    """
    if current_user.role != UserRole.RECRUITER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized. Recruiter access required.",
        )
    
    if current_user.status == UserStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your recruiter account is currently awaiting Super Admin approval.",
        )
    elif current_user.status == UserStatus.REJECTED:
        detail = "Your recruiter account has not been approved."
        if current_user.rejection_reason:
            detail += f" Reason: {current_user.rejection_reason}"
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )
    elif current_user.status == UserStatus.SUSPENDED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your recruiter account has been suspended. Please contact the administrator.",
        )
    
    return current_user


def get_current_super_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure current user is a super admin.
    
    Raises:
        HTTPException: 403 if not a super admin
    """
    if current_user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized. Super Admin access required.",
        )
    
    return current_user


# ============================================================================
# REGISTRATION & LOGIN
# ============================================================================

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_recruiter(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new recruiter account.
    
    Account will be in PENDING status until approved by Super Admin.
    """
    try:
        # Validate email format
        if not validate_email(request.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email address format"
            )
        
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == request.email.lower()).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address already registered"
            )
        
        # Validate password strength
        is_valid, error_message = validate_password_strength(request.password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Create new user
        user = User(
            id=generate_user_id(),
            email=request.email.lower(),
            hashed_password=hash_password(request.password),
            full_name=request.full_name,
            phone=request.phone,
            company=request.company,
            designation=request.designation,
            experience_years=request.experience_years,
            role=UserRole.RECRUITER,
            status=UserStatus.PENDING,
            is_active=1,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"New recruiter registered: {user.email} (ID: {user.id})")
        
        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            phone=user.phone,
            company=user.company,
            designation=user.designation,
            experience_years=user.experience_years,
            role=user.role,
            status=user.status,
            created_at=user.created_at,
            last_login=user.last_login
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed. Please try again."
        )


@router.post("/login", response_model=LoginResponse)
async def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT token.
    
    Checks account status and role before allowing login.
    """
    try:
        # Find user by email
        user = db.query(User).filter(User.email == request.email.lower()).first()
        
        if not user or not verify_password(request.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been deactivated. Please contact support.",
            )
        
        # Check account status for recruiters
        if user.role == UserRole.RECRUITER:
            if user.status == UserStatus.PENDING:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your recruiter account is currently awaiting Super Admin approval.",
                )
            elif user.status == UserStatus.REJECTED:
                detail = "Your recruiter account has not been approved. Please contact the administrator."
                if user.rejection_reason:
                    detail += f" Reason: {user.rejection_reason}"
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=detail,
                )
            elif user.status == UserStatus.SUSPENDED:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your recruiter account has been suspended. Please contact the administrator.",
                )
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        # Create access token
        access_token = create_access_token(
            data={
                "user_id": user.id,
                "email": user.email,
                "role": user.role.value
            }
        )
        
        logger.info(f"User logged in: {user.email} (Role: {user.role.value})")
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                phone=user.phone,
                company=user.company,
                designation=user.designation,
                experience_years=user.experience_years,
                role=user.role,
                status=user.status,
                created_at=user.created_at,
                last_login=user.last_login
            )
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed for {request.email}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again."
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current authenticated user information."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        company=current_user.company,
        designation=current_user.designation,
        experience_years=current_user.experience_years,
        role=current_user.role,
        status=current_user.status,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout current user.
    
    Note: JWT tokens are stateless, so logout is handled client-side by removing the token.
    This endpoint is here for logging purposes and future session management.
    """
    logger.info(f"User logged out: {current_user.email}")
    return {"message": "Logged out successfully"}


# ============================================================================
# SUPER ADMIN: USER MANAGEMENT
# ============================================================================

@router.get("/admin/users", response_model=UserListResponse)
async def list_users(
    status_filter: Optional[str] = None,
    role_filter: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    current_user: User = Depends(get_current_super_admin),
    db: Session = Depends(get_db)
):
    """
    List all users (Super Admin only).
    
    Supports filtering by status and role, with pagination.
    """
    try:
        query = db.query(User)
        
        # Apply filters
        if status_filter:
            query = query.filter(User.status == status_filter)
        
        if role_filter:
            query = query.filter(User.role == role_filter)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        users = query.order_by(User.created_at.desc()).offset(offset).limit(page_size).all()
        
        return UserListResponse(
            users=[
                UserResponse(
                    id=u.id,
                    email=u.email,
                    full_name=u.full_name,
                    phone=u.phone,
                    company=u.company,
                    designation=u.designation,
                    experience_years=u.experience_years,
                    role=u.role,
                    status=u.status,
                    created_at=u.created_at,
                    last_login=u.last_login
                ) for u in users
            ],
            total=total,
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"Failed to list users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users"
        )


@router.post("/admin/users/manage", response_model=UserResponse)
async def manage_user(
    request: UserApprovalRequest,
    current_user: User = Depends(get_current_super_admin),
    db: Session = Depends(get_db)
):
    """
    Approve, reject, suspend, or reactivate a user (Super Admin only).
    """
    try:
        user = db.query(User).filter(User.id == request.user_id).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if request.action == "approve":
            user.status = UserStatus.APPROVED
            user.approved_by = current_user.id
            user.approved_at = datetime.utcnow()
            user.rejection_reason = None
            logger.info(f"User approved: {user.email} by {current_user.email}")
            
        elif request.action == "reject":
            if not request.rejection_reason:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Rejection reason is required"
                )
            user.status = UserStatus.REJECTED
            user.rejection_reason = request.rejection_reason
            logger.info(f"User rejected: {user.email} by {current_user.email}")
            
        elif request.action == "suspend":
            user.status = UserStatus.SUSPENDED
            logger.info(f"User suspended: {user.email} by {current_user.email}")
            
        elif request.action == "reactivate":
            user.status = UserStatus.APPROVED
            user.approved_by = current_user.id
            user.approved_at = datetime.utcnow()
            user.rejection_reason = None
            logger.info(f"User reactivated: {user.email} by {current_user.email}")
        
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        
        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            phone=user.phone,
            company=user.company,
            designation=user.designation,
            experience_years=user.experience_years,
            role=user.role,
            status=user.status,
            created_at=user.created_at,
            last_login=user.last_login
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to manage user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user status"
        )
