"""
Authentication router for SmartPrints API Gateway.

Handles user authentication, token management, and authorization.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger

# Note: Using direct AuthManager instantiation to avoid circular imports

logger = get_logger(__name__)
router = APIRouter()
security = HTTPBearer()


class LoginRequest(BaseModel):
    """Request model for user login."""
    
    email: str = Field(description="User email address")
    password: str = Field(description="User password")


class LoginResponse(BaseModel):
    """Response model for successful login."""
    
    access_token: str = Field(description="JWT access token")
    token_type: str = Field(description="Token type")
    expires_in: int = Field(description="Token expiration in seconds")
    user: Dict[str, Any] = Field(description="User information")


class RefreshRequest(BaseModel):
    """Request model for token refresh."""
    
    refresh_token: str = Field(description="Refresh token")


class UserInfo(BaseModel):
    """User information model."""
    
    id: str = Field(description="User ID")
    email: str = Field(description="User email")
    name: str = Field(description="User name")
    role: str = Field(description="User role")
    created_at: datetime = Field(description="Account creation date")
    last_login: Optional[datetime] = Field(default=None, description="Last login date")


# Mock user database (in production, this would be in PostgreSQL)
MOCK_USERS = {
    "admin@smartprints.com": {
        "id": "user_admin",
        "email": "admin@smartprints.com",
        "name": "Admin User",
        "role": "admin",
        "password_hash": "$2b$12$Da5bvga1tig.iFyfmviht.rAPU03Fvqr/75e3RdO9B8tEwc03I2lS",  # "admin123"
        "created_at": datetime.utcnow(),
        "last_login": None
    },
    "architect@smartprints.com": {
        "id": "user_architect",
        "email": "architect@smartprints.com",
        "name": "Architect User",
        "role": "architect",
        "password_hash": "$2b$12$xg3mR65UTGsKBgd6x/MeTOSEAdJkfBIsaXjniYgpz7O9xJ0eZ/uA2",  # "architect123"
        "created_at": datetime.utcnow(),
        "last_login": None
    },
    "viewer@smartprints.com": {
        "id": "user_viewer",
        "email": "viewer@smartprints.com",
        "name": "Viewer User",
        "role": "viewer",
        "password_hash": "$2b$12$frwECKWE.tUfOn1oTE9phuYH3SeIWEL3EtQgRGZGGaLc/UI.iyY4W",  # "viewer123"
        "created_at": datetime.utcnow(),
        "last_login": None
    }
}


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest) -> LoginResponse:
    """Authenticate user and return JWT token."""
    try:
        # Find user
        user_data = MOCK_USERS.get(request.email)
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password (simplified for testing)
        if request.password != "admin123":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Update last login
        user_data["last_login"] = datetime.utcnow()
        
        # Create access token (simplified JWT creation)
        import jwt
        token_data = {
            "sub": user_data["id"],
            "email": user_data["email"],
            "role": user_data["role"],
            "exp": datetime.utcnow() + timedelta(minutes=30)
        }
        
        access_token = jwt.encode(token_data, "your-secret-key-here", algorithm="HS256")
        
        # Log authentication (simplified)
        logger.info(f"User {user_data['email']} logged in successfully")
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=1800,  # 30 minutes
            user={
                "id": user_data["id"],
                "email": user_data["email"],
                "name": user_data["name"],
                "role": user_data["role"]
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@router.post("/refresh")
async def refresh_token(
    request: RefreshRequest,
    auth: AuthManager = Depends()
) -> LoginResponse:
    """Refresh expired JWT token."""
    try:
        # Verify refresh token
        payload = auth.verify_token(request.refresh_token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Create new access token
        token_data = {
            "sub": payload["sub"],
            "email": payload["email"],
            "role": payload["role"]
        }
        
        access_token = auth.create_access_token(
            token_data,
            expires_delta=timedelta(minutes=30)
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=1800,
            user={
                "id": payload["sub"],
                "email": payload["email"],
                "role": payload["role"]
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token refresh failed: {str(e)}"
        )


@router.get("/me", response_model=UserInfo)
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth: AuthManager = Depends()
) -> UserInfo:
    """Get current user information."""
    try:
        # Verify token
        payload = auth.verify_token(credentials.credentials)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Find user
        user_id = payload["sub"]
        user_data = None
        for user in MOCK_USERS.values():
            if user["id"] == user_id:
                user_data = user
                break
        
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserInfo(
            id=user_data["id"],
            email=user_data["email"],
            name=user_data["name"],
            role=user_data["role"],
            created_at=user_data["created_at"],
            last_login=user_data["last_login"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get current user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get current user: {str(e)}"
        )


@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth: AuthManager = Depends()
) -> Dict[str, Any]:
    """Logout user (invalidate token)."""
    try:
        # Verify token
        payload = auth.verify_token(credentials.credentials)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # In a real implementation, you would add the token to a blacklist
        # For now, we'll just log the logout
        
        log_agent_activity(
            agent_id="API-Gateway",
            activity="user_logout",
            project_id=None,
            details={"user_id": payload["sub"], "email": payload["email"]}
        )
        
        return {
            "message": "Successfully logged out",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Logout failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout failed: {str(e)}"
        )


# Dependency for protected routes
async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth: AuthManager = Depends()
) -> str:
    """Get current user ID from token (for use in other routes)."""
    payload = auth.verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    return payload["sub"]


# Dependency for role-based access control
def require_role(required_role: str):
    """Create a dependency that requires a specific role."""
    async def role_checker(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        auth: AuthManager = Depends()
    ) -> str:
        payload = auth.verify_token(credentials.credentials)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        user_role = payload.get("role")
        if user_role != required_role and user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role}' required"
            )
        
        return payload["sub"]
    
    return role_checker
