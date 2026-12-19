from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from api.models import Product, Order
from django.core.cache import cache

@receiver([post_save, post_delete], sender= Product)
def invalidate_product_cache(sender, instance, **kwargs):
    """
    Invalidate product list when a product is created, updated and deleted
    """
    print("clearing product cache")

    # clear product list cahes 
    cache.delete_pattern('*product_list*')



def get_user_orders(user_id):
    cache_key = f'order_list_user_{user_id}'

    orders = cache.get(cache_key)

    if orders is None:
        orders = list(
            Order.objects.filter(user_id=user_id)
        )
        cache.set(cache_key, orders, timeout=3600)

    return orders


@receiver([post_save, post_delete], sender= Order)
def invalidate_order_cache(sender, instance, **kwargs):
    """
    Invalidate product list when a product is created, updated and deleted
    """
    print(f"Clearing order cache for user {instance.user_id}")

    # clear product list cahes 
    cache.delete_pattern(f'order_list_user_{instance.user_id}')