import boto3
from datetime import datetime, timedelta
from app.core.config import settings

class S3Service:
    def __init__(self):
        self.client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket = settings.S3_BUCKET
    
    async def upload_file(self, file_data: bytes, key: str) -> str:
        """Upload file to S3 and return its URL"""
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=file_data,
            ContentType='video/mp4'
        )
        
        return f"https://{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
    
    def get_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate a presigned URL for temporary access"""
        return self.client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': self.bucket,
                'Key': key
            },
            ExpiresIn=expires_in
        )

s3_service = S3Service()