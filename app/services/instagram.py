from typing import Dict, Optional
import aiohttp
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.encryption import token_encryption
from app.models.models import IGAccount

class InstagramAPIService:
    def __init__(self):
        self.api_base = "https://graph.instagram.com"
        
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def create_container(
        self,
        account: IGAccount,
        media_url: str,
        caption: str
    ) -> Dict:
        """Create a media container for publishing"""
        access_token = token_encryption.decrypt_token(account.access_token)
        
        async with aiohttp.ClientSession() as session:
            # Create container
            async with session.post(
                f"{self.api_base}/v1/media",
                params={
                    "access_token": access_token,
                    "video_url": media_url,
                    "media_type": "VIDEO",
                    "caption": caption
                }
            ) as response:
                data = await response.json()
                if "error" in data:
                    raise Exception(f"Instagram API error: {data['error']['message']}")
                return data

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def publish_container(
        self,
        account: IGAccount,
        container_id: str
    ) -> Dict:
        """Publish a media container"""
        access_token = token_encryption.decrypt_token(account.access_token)
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.api_base}/v1/media_publish",
                params={
                    "access_token": access_token,
                    "creation_id": container_id
                }
            ) as response:
                data = await response.json()
                if "error" in data:
                    raise Exception(f"Instagram API error: {data['error']['message']}")
                return data

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def get_media_status(
        self,
        account: IGAccount,
        media_id: str
    ) -> Dict:
        """Check status of media item"""
        access_token = token_encryption.decrypt_token(account.access_token)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.api_base}/v1/{media_id}",
                params={
                    "access_token": access_token,
                    "fields": "status_code,status"
                }
            ) as response:
                data = await response.json()
                if "error" in data:
                    raise Exception(f"Instagram API error: {data['error']['message']}")
                return data

instagram_api = InstagramAPIService()