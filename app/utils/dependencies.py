from fastapi import Header, HTTPException, status
from typing import Optional


async def get_user_info(
    x_username: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
) -> dict:
    """
    Extract user information from request headers
    
    Args:
        x_username: Username from header
        x_user_role: User role from header
    
    Returns:
        Dictionary with user information
    
    Raises:
        HTTPException: If headers are missing
    """
    if not x_username or not x_user_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required headers: X-Username and X-User-Role"
        )
    
    return {
        "username": x_username,
        "role": x_user_role
    }


def require_super_user(user_info: dict) -> None:
    """
    Check if user has superUser role
    
    Args:
        user_info: User information dictionary
    
    Raises:
        HTTPException: If user is not a superUser
    """
    if user_info.get("role") != "superUser":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superUser can perform this action"
        )
