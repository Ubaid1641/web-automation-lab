import asyncio
from bot.reporting import get_logger, take_screenshot

logger = get_logger()

async def retry_on_server_error(func, *args, **kwargs):
    max_retries = 3
    base_delay = 2
    
    page = kwargs.get('page') if 'page' in kwargs else (args[0] if args else None)
    
    for attempt in range(1, max_retries + 1):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Attempt {attempt}/{max_retries} failed: {e}")
            
            if attempt < max_retries:
                delay = base_delay * (2 ** (attempt - 1))
                logger.info(f"Waiting {delay}s before retry...")
                
                if page:
                    try:
                        await take_screenshot(page, f"error_retry_{attempt}")
                    except:
                        pass
                
                await asyncio.sleep(delay)
            else:
                logger.critical("Max retries reached. Raising exception.")
                raise