# In context_processors.py
from .models import Category

def categories_context(request):
    """Add categories to all templates"""
    return {
        'all_categories': Category.objects.filter(is_active=True),
    }