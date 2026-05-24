import json

import redis

redis_client = redis.Redis(
    host='127.0.0.1',
    port=6379,
    db=0,
    decode_responses=True
)


CACHE_TTL = 300  # 5 minutes


def get_cache(key):

    data = redis_client.get(key)

    if data:

        print(f"CACHE HIT: {key}")

        return json.loads(data)

    print(f"CACHE MISS: {key}")

    return None


def set_cache(key, value):

    redis_client.setex(
        key,
        CACHE_TTL,
        json.dumps(value, default=str)
    )

    print(f"CACHE SET: {key}")


def delete_cache(key):

    redis_client.delete(key)

    print(f"CACHE DELETED: {key}")