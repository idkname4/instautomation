import json
import aiohttp
from typing import Dict, List
from app.core.config import settings

class LLMService:
    def __init__(self):
        # This is a placeholder - replace with your chosen LLM API endpoint
        self.api_endpoint = "your_llm_api_endpoint"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings.LLM_API_KEY}"
        }

    async def analyze_niche(self, content: List[Dict]) -> Dict:
        """Analyze Instagram content to detect niche and audience"""
        prompt = self._build_niche_analysis_prompt(content)
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_endpoint,
                headers=self.headers,
                json={
                    "prompt": prompt,
                    "max_tokens": 500,
                    "temperature": 0.7
                }
            ) as response:
                result = await response.json()
                return json.loads(result["choices"][0]["text"])

    async def generate_concept(self, niche: str, style: str) -> Dict:
        """Generate video concept based on niche and style"""
        prompt = self._build_concept_generation_prompt(niche, style)
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.api_endpoint,
                headers=self.headers,
                json={
                    "prompt": prompt,
                    "max_tokens": 1000,
                    "temperature": 0.8
                }
            ) as response:
                result = await response.json()
                return json.loads(result["choices"][0]["text"])

    def _build_niche_analysis_prompt(self, content: List[Dict]) -> str:
        return f"""Analyze the following Instagram content and identify:
1. Primary content niche
2. Target audience demographics
3. Key themes and topics
4. Content style and tone
5. Engagement patterns

Content:
{json.dumps(content, indent=2)}

Provide analysis in JSON format with the following structure:
{{
    "niche": "string",
    "audience": {{
        "age_range": "string",
        "interests": ["string"],
        "demographics": ["string"]
    }},
    "themes": ["string"],
    "style": "string",
    "engagement_insights": ["string"]
}}"""

    def _build_concept_generation_prompt(self, niche: str, style: str) -> str:
        return f"""Generate a video concept for Instagram that fits the following:
Niche: {niche}
Style: {style}

Create a concept that includes:
1. Video script
2. Visual description
3. Music style
4. Caption and hashtags

Provide the concept in JSON format with the following structure:
{{
    "title": "string",
    "duration": "string",
    "script": {{
        "narration": "string",
        "visual_scenes": [
            {{
                "description": "string",
                "duration": "string"
            }}
        ]
    }},
    "music": {{
        "style": "string",
        "mood": "string"
    }},
    "instagram_post": {{
        "caption": "string",
        "hashtags": ["string"]
    }}
}}"""

llm_service = LLMService()