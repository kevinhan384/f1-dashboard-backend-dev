from django.core.cache import cache
from django.db.models import F
from .models import DriverComparison

# Key for Redis Sorted Set
LEADERBOARD_KEY = "f1:popular_comparisons"

def normalize_drivers(d1, d2):
    """Sorts drivers alphabetically to ensure HAM-VER and VER-HAM are treated as the same."""
    return sorted([d1, d2])

def record_comparison(driver_a, driver_b):
    d1, d2 = normalize_drivers(driver_a, driver_b)
    pair_key = f"{d1}-{d2}"

    # 1. Update Redis (Fast, Real-time)
    # zincrby increments the score of the member in the sorted set
    # Note: django-redis exposes the raw client via .get_client() or .con
    # But for simplicity, we can use the raw redis command if using the default client
    try:
        redis_client = cache.client.get_client()
        redis_client.zincrby(LEADERBOARD_KEY, 1, pair_key)
    except Exception as e:
        print(f"Redis error: {e}")

    # 2. Update Database (Persistence)
    # Using F() expressions avoids race conditions in SQL
    obj, _ = DriverComparison.objects.get_or_create(driver_1=d1, driver_2=d2)
    obj.count = F('count') + 1
    obj.save()

def get_popular_comparisons(limit=5):
    """
    Fetches top comparisons from Redis. 
    Falls back to DB if Redis is empty (e.g., after a restart).
    """
    redis_client = cache.client.get_client()
    
    # Get top 'limit' items, sorted by score descending (zrevrange)
    # with_scores=True returns tuples: [('HAM-VER', 150.0), ('NOR-RIC', 120.0)]
    top_pairs = redis_client.zrevrange(LEADERBOARD_KEY, 0, limit-1, withscores=True)

    if not top_pairs:
        # Fallback: Populate Redis from DB if it's empty
        return _populate_redis_from_db(limit)

    # Format for Frontend
    results = []
    for member, score in top_pairs:
        # member is bytes in Redis, decode to string
        d1, d2 = member.decode('utf-8').split('-')
        results.append({
            "driver1": d1,
            "driver2": d2,
            "count": int(score)
        })
    return results

def _populate_redis_from_db(limit):
    """Refills Redis cache from the SQL database."""
    top_db = DriverComparison.objects.order_by('-count')[:20] # Get top 20 to seed cache
    redis_client = cache.client.get_client()
    
    formatted_results = []
    
    for item in top_db:
        pair_key = f"{item.driver_1}-{item.driver_2}"
        # Add to Redis
        redis_client.zadd(LEADERBOARD_KEY, {pair_key: item.count})
        
        if len(formatted_results) < limit:
            formatted_results.append({
                "driver1": item.driver_1,
                "driver2": item.driver_2,
                "count": item.count
            })
            
    return formatted_results