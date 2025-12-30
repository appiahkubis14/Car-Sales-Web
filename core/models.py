from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from django.utils.text import slugify
import uuid

class Category(models.Model):
    """Car categories like Sedan, SUV, Convertible, etc."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    icon = models.CharField(max_length=100, blank=True, help_text="Icon class or image path")
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Car(models.Model):
    """Main car listing model"""
    
    # Car status choices
    STATUS_CHOICES = [
        ('new', 'New'),
        ('used', 'Used'),
        ('certified', 'Certified Pre-Owned'),
    ]
    
    TAG_CHOICES = [
        ('new', 'New'),
        ('trending', 'Trending'),
        ('featured', 'Featured'),
        ('sale', 'On Sale'),
        ('sold', 'Sold'),
    ]
    
    # Basic information
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='cars')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='used')
    tag = models.CharField(max_length=20, choices=TAG_CHOICES, blank=True)
    
    # Pricing
    price = models.DecimalField(max_digits=12, decimal_places=2)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, help_text="Monthly payment option")
    is_negotiable = models.BooleanField(default=False)
    
    # Specifications
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1900),
            MaxValueValidator(2025)
        ]
    )
    mileage = models.PositiveIntegerField(help_text="Miles")
    fuel_type = models.CharField(max_length=50, choices=[
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
        ('cng', 'CNG'),
        ('lpg', 'LPG'),
    ])
    transmission = models.CharField(max_length=50, choices=[
        ('automatic', 'Automatic'),
        ('manual', 'Manual'),
        ('semi-automatic', 'Semi-Automatic'),
        ('cvt', 'CVT'),
    ])
    engine_size = models.CharField(max_length=50, blank=True, help_text="e.g., 3.0L")
    horsepower = models.PositiveIntegerField(blank=True, null=True)
    torque = models.CharField(max_length=50, blank=True)
    cylinders = models.PositiveIntegerField(blank=True, null=True)
    engine_layout = models.CharField(max_length=100, blank=True)
    engine_configuration = models.CharField(max_length=100, blank=True)
    
    # Body and interior
    color = models.CharField(max_length=50)
    interior_color = models.CharField(max_length=50, blank=True)
    doors = models.PositiveIntegerField(default=4)
    seats = models.PositiveIntegerField(default=5)
    drive_type = models.CharField(max_length=50, choices=[
        ('fwd', 'Front Wheel Drive'),
        ('rwd', 'Rear Wheel Drive'),
        ('awd', 'All Wheel Drive'),
        ('4wd', 'Four Wheel Drive'),
    ], blank=True)
    
    # Features
    features = models.TextField(blank=True, help_text="Comma-separated list of features")
    description = models.TextField()
    
    # Location
    location = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    
    # Contact information
    dealer = models.ForeignKey('Dealer', on_delete=models.SET_NULL, null=True, blank=True, related_name='cars')
    contact_name = models.CharField(max_length=100, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_whatsapp = models.CharField(max_length=20, blank=True)
    
    # Stats
    views = models.PositiveIntegerField(default=0)
    wishlist_count = models.PositiveIntegerField(default=0)
    
    # Status flags
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_sold = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_date = models.DateField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['price']),
            models.Index(fields=['make', 'model']),
            models.Index(fields=['is_featured', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.year}-{self.make}-{self.model}")
            self.slug = f"{base_slug}-{str(uuid.uuid4())[:8]}"
        super().save(*args, **kwargs)
    
    def get_features_list(self):
        """Return features as a list"""
        if self.features:
            return [feature.strip() for feature in self.features.split(',')]
        return []
    
    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])

    def get_absolute_url(self):
        return reverse('car_detail', kwargs={'slug': self.slug})
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model}"

class CarImage(models.Model):
    """Multiple images for each car"""
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='cars/images/')
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['display_order', 'created_at']
    
    def __str__(self):
        
        return f"Image for {self.car}"

class Dealer(models.Model):
    """Car dealer information"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='dealers/logos/', blank=True, null=True)
    profile_image = models.ImageField(upload_to='dealers/profiles/', blank=True, null=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    total_listings = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Wishlist(models.Model):
    """User wishlist for cars"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'car']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.car}"

class Inquiry(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='inquiries')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    privacy_policy_accepted = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Inquiries"
    
    def __str__(self):
        return f"Inquiry for {self.car} from {self.name}"

class TestDrive(models.Model):
    """Test drive booking"""
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='test_drives')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    preferred_date = models.DateField()
    preferred_time = models.TimeField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Test Drive: {self.car} - {self.name}"

class FeaturedCar(models.Model):
    """Featured cars section"""
    car = models.OneToOneField(Car, on_delete=models.CASCADE, related_name='featured')
    display_order = models.PositiveIntegerField(default=0)
    featured_from = models.DateTimeField(auto_now_add=True)
    featured_to = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['display_order']
    
    def __str__(self):
        return f"Featured: {self.car}"

class Review(models.Model):
    """Car reviews"""
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100, blank=True)
    rating = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review for {self.car} - Rating: {self.rating}"

class ContactMessage(models.Model):
    """General contact messages"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    is_responded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Message from {self.name}"

class SiteConfiguration(models.Model):
    """Site-wide configuration"""
    site_name = models.CharField(max_length=100, default="AutoVault")
    contact_phone = models.CharField(max_length=20, default="+1-654-452-1505")
    contact_email = models.EmailField(default="contact@autovault.com")
    address = models.TextField(blank=True)
    facebook_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    whatsapp_number = models.CharField(max_length=20, blank=True)
    telegram_username = models.CharField(max_length=100, blank=True)
    google_maps_api_key = models.CharField(max_length=200, blank=True)
    default_currency = models.CharField(max_length=10, default="USD")
    currency_symbol = models.CharField(max_length=5, default="$")
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Site Configuration"
    
    def __str__(self):
        return "Site Configuration"
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists
        self.pk = 1
        super().save(*args, **kwargs)

class NewsletterSubscriber(models.Model):
    """Newsletter subscribers"""
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    unsubscribed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return self.email

# Signal to update car's wishlist count
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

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