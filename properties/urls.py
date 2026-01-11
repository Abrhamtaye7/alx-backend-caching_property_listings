from django.urls import path
from .views import property_list
from django.core.cache import cache
from .models import Property
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django_redis import get_redis_connection
import logging

from .utils import get_all_properties

urlpatterns = [
    path("", property_list, name="property_list"),
]

@cache_page(60 * 15)
def property_list(request):
    properties = get_all_properties().values(
        "id", "title", "description", "price", "location", "created_at"
    )
    return JsonResponse(list(properties), safe=False)

def get_all_properties():
    """
    Returns all properties, using Redis (Django cache) to avoid hitting the DB.

    Cache key: 'all_properties'
    TTL: 3600 seconds (1 hour)
    """
    cached = cache.get("all_properties")
    if cached is not None:
        return cached

    queryset = Property.objects.all()
    cache.set("all_properties", queryset, 3600)
    return queryset
logger = logging.getLogger(__name__)


def get_redis_cache_metrics():
    """
    Fetch Redis cache hit/miss metrics and compute hit ratio.

    Returns:
        dict: {
            "hits": int,
            "misses": int,
            "hit_ratio": float
        }
    """
    conn = get_redis_connection("default")
    info = conn.info()

    hits = int(info.get("keyspace_hits", 0))
    misses = int(info.get("keyspace_misses", 0))

    total = hits + misses
    hit_ratio = (hits / total) if total > 0 else 0.0

    logger.info(
        "Redis cache metrics: hits=%s misses=%s hit_ratio=%.4f",
        hits,
        misses,
        hit_ratio,
    )

    return {
        "hits": hits,
        "misses": misses,
        "hit_ratio": hit_ratio,
    }
