import redis.asyncio as redis

redis_pool = redis.ConnectionPool(host='localhost', port=6379, db=0, decode_responses=True)

async def get_redis():
    client = redis.Redis(connection_pool=redis_pool)
    try:
        yield client
    finally:
        await client.close()