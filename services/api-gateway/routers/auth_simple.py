"""
Simple Authentication router for SmartPrints API Gateway.

Handles user authentication with simplified JWT token management.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import jwt

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from services.shared.logging import get_logger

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
        "created_at": datetime.utcnow(),
        "last_login": None
    },
    "architect@smartprints.com": {
        "id": "user_architect",
        "email": "architect@smartprints.com",
        "name": "Architect User",
        "role": "architect",
        "created_at": datetime.utcnow(),
        "last_login": None
    },
    "viewer@smartprints.com": {
        "id": "user_viewer",
        "email": "viewer@smartprints.com",
        "name": "Viewer User",
        "role": "viewer",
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


@router.get("/me", response_model=UserInfo)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserInfo:
    """Get current user information."""
    try:
        # Decode JWT token
        token = credentials.credentials
        payload = jwt.decode(token, "your-secret-key-here", algorithms=["HS256"])
        
        # Find user
        user_id = payload.get("sub")
        user_data = None
        for user in MOCK_USERS.values():
            if user["id"] == user_id:
                user_data = user
                break
        
        if not user_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return UserInfo(**user_data)
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception as e:
        logger.error(f"Get user failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Get user failed: {str(e)}"
        )


@router.post("/logout")
async def logout():
    """Logout user (simplified - just return success)."""
    return {"message": "Logged out successfully"}
