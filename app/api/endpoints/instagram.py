from datetime import datetime, timedelta
from typing import List
import aiohttp
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.core.encryption import token_encryption
from app.db.session import get_session
from app.models.models import User, IGAccount
from pydantic import BaseModel

router = APIRouter()

class IGAccountResponse(BaseModel):
    id: int
    instagram_id: str
    username: str
    created_at: datetime

class IGAuthResponse(BaseModel):
    auth_url: str

@router.get("/connect", response_model=IGAuthResponse)
async def instagram_connect():
    """Get Instagram OAuth URL for connecting account"""
    auth_url = (
        f"https://api.instagram.com/oauth/authorize?"
        f"client_id={settings.INSTAGRAM_CLIENT_ID}&"
        f"redirect_uri={settings.INSTAGRAM_REDIRECT_URI}&"
        f"scope=instagram_basic,instagram_content_publish&"
        f"response_type=code"
    )
    return {"auth_url": auth_url}

@router.get("/callback")
async def instagram_callback(
    code: str,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Handle Instagram OAuth callback and store account"""
    try:
        # Exchange code for access token
        async with aiohttp.ClientSession() as http_session:
            async with http_session.post(
                "https://api.instagram.com/oauth/access_token",
                data={
                    "client_id": settings.INSTAGRAM_CLIENT_ID,
                    "client_secret": settings.INSTAGRAM_CLIENT_SECRET,
                    "grant_type": "authorization_code",
                    "redirect_uri": settings.INSTAGRAM_REDIRECT_URI,
                    "code": code,
                }
            ) as response:
                token_data = await response.json()
                if "error" in token_data:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=token_data["error_message"]
                    )
                
                # Get long-lived token
                async with http_session.get(
                    "https://graph.instagram.com/access_token",
                    params={
                        "grant_type": "ig_exchange_token",
                        "client_secret": settings.INSTAGRAM_CLIENT_SECRET,
                        "access_token": token_data["access_token"],
                    }
                ) as response:
                    long_lived_data = await response.json()
                    
                # Get user profile
                async with http_session.get(
                    f"https://graph.instagram.com/me",
                    params={
                        "fields": "id,username",
                        "access_token": long_lived_data["access_token"],
                    }
                ) as response:
                    profile_data = await response.json()

        # Encrypt token before storing
        encrypted_token = token_encryption.encrypt_token(long_lived_data["access_token"])
        
        # Store or update account
        stmt = select(IGAccount).where(IGAccount.instagram_id == profile_data["id"])
        result = await session.execute(stmt)
        account = result.scalar_one_or_none()
        
        if account:
            account.access_token = encrypted_token
            account.token_expires_at = datetime.utcnow() + timedelta(seconds=long_lived_data["expires_in"])
        else:
            account = IGAccount(
                user_id=current_user.id,
                instagram_id=profile_data["id"],
                username=profile_data["username"],
                access_token=encrypted_token,
                token_expires_at=datetime.utcnow() + timedelta(seconds=long_lived_data["expires_in"])
            )
            session.add(account)
        
        await session.commit()
        return {"message": "Instagram account connected successfully"}
                
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/accounts", response_model=List[IGAccountResponse])
async def list_accounts(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """List connected Instagram accounts"""
    stmt = select(IGAccount).where(IGAccount.user_id == current_user.id)
    result = await session.execute(stmt)
    accounts = result.scalars().all()
    return accounts