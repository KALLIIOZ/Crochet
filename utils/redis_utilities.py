import json
from functools import wraps

from models.user import User
from config.cache import get_cache, set_cache
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

def cache_response(key_func, ttl=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            key = key_func(*args, **kwargs)
            cached = await get_cache(key)
            if cached:
                return json.loads(cached)
            result = await func(*args, **kwargs)
            encoded_result = jsonable_encoder(result)
            await set_cache(key, json.dumps(encoded_result), ttl)
            return result
        return wrapper
    return decorator

def products_cache_key(*args, **kwargs):
    return "products:all"