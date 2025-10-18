import boto3
from app.core.config import settings

class TTSService:
    def __init__(self):
        self.client = boto3.client(
            'polly',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
    
    async def generate_speech(self, text: str, voice_id: str = "Joanna") -> bytes:
        """Generate speech from text using Amazon Polly"""
        response = self.client.synthesize_speech(
            Text=text,
            OutputFormat="mp3",
            VoiceId=voice_id,
            Engine="neural"
        )
        
        return response['AudioStream'].read()

tts_service = TTSService()