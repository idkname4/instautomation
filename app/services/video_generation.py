from abc import ABC, abstractmethod
import aiohttp
from typing import Dict, Optional

class VideoGenerationAdapter(ABC):
    @abstractmethod
    async def generate_video(self, prompt: str, duration: int) -> str:
        """Generate video and return URL"""
        pass

class PikaAdapter(VideoGenerationAdapter):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.pika.art/v1/generate"
        
    async def generate_video(self, prompt: str, duration: int) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "prompt": prompt,
                    "duration": duration,
                }
            ) as response:
                data = await response.json()
                return data["video_url"]

class RunwayAdapter(VideoGenerationAdapter):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.runwayml.com/v1/generate"
        
    async def generate_video(self, prompt: str, duration: int) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "prompt": prompt,
                    "duration": duration,
                }
            ) as response:
                data = await response.json()
                return data["video_url"]

class StabilityAdapter(VideoGenerationAdapter):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://api.stability.ai/v1/generation/video"
        
    async def generate_video(self, prompt: str, duration: int) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "text_prompts": [{"text": prompt}],
                    "duration": duration,
                }
            ) as response:
                data = await response.json()
                return data["video_url"]