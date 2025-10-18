@celery.task(base=AsyncTask)
async def process_instagram_publish(post_id: int):
    """Process Instagram publishing job"""
    async with AsyncSession() as session:
        post = await session.get(Post, post_id)
        if not post:
            return
            
        try:
            post.status = "processing"
            await session.commit()
            
            # Get account for publishing
            account = await session.get(IGAccount, post.ig_account_id)
            if not account:
                raise Exception("Instagram account not found")
                
            # Create media container
            container_data = await instagram_api.create_container(
                account=account,
                media_url=post.media_url,
                caption=post.caption
            )
            
            # Wait for container processing
            container_id = container_data["id"]
            status_data = await instagram_api.get_media_status(account, container_id)
            
            while status_data.get("status_code") != "FINISHED":
                if status_data.get("status_code") == "ERROR":
                    raise Exception(f"Container processing failed: {status_data.get('status')}")
                await asyncio.sleep(5)
                status_data = await instagram_api.get_media_status(account, container_id)
            
            # Publish the container
            publish_data = await instagram_api.publish_container(account, container_id)
            
            # Update post with success
            post.status = "published"
            post.instagram_post_id = publish_data["id"]
            post.metadata = {
                **post.metadata,
                "published_at": datetime.utcnow().isoformat(),
                "container_id": container_id
            }
            
        except Exception as e:
            post.status = "failed"
            post.metadata = {
                **post.metadata,
                "error": str(e),
                "error_at": datetime.utcnow().isoformat()
            }
            
        finally:
            await session.commit()