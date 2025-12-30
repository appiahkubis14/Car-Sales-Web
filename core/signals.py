# Signal to update car's wishlist count
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from core.models import Dealer, Wishlist

@receiver([post_save, post_delete], sender=Wishlist)
def update_wishlist_count(sender, instance, **kwargs):
    """Update wishlist count for a car"""
    car = instance.car
    car.wishlist_count = car.wishlisted_by.count()
    car.save(update_fields=['wishlist_count'])

@receiver(post_save, sender=Dealer)
def update_dealer_listings_count(sender, instance, **kwargs):
    """Update dealer's total listings count"""
    instance.total_listings = instance.cars.count()
    instance.save(update_fields=['total_listings'])