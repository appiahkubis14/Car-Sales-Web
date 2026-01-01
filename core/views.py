from django.shortcuts import render
from django.urls import reverse

from core import models
from core.models import Wishlist, Car
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
# Create your views here.

def home(request):
    return render(request, 'core/index.html')

def about(request):
    return render(request, 'core/about.html')


# def car_list(request):
#     return render(request, 'core/portfolio.html')

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Car, Category, CarImage

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.http import JsonResponse
from .models import Car

def car_list(request):
    # Get all active cars
    cars = Car.objects.filter(is_active=True, is_sold=False).order_by('-created_at')
    
    # Apply filters from GET parameters
    search = request.GET.get('search')
    make = request.GET.get('make')
    model = request.GET.get('model')
    price = request.GET.get('price')
    
    # Search filter
    if search:
        cars = cars.filter(
            Q(title__icontains=search) |
            Q(make__icontains=search) |
            Q(model__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Make filter
    if make:
        cars = cars.filter(make__iexact=make)
    
    # Model filter
    if model:
        cars = cars.filter(model__icontains=model)
    
    # Price filter
    if price:
        if price == 'under_10000':
            cars = cars.filter(price__lt=10000)
        elif price == '10000_20000':
            cars = cars.filter(price__range=(10000, 20000))
        elif price == '20000_30000':
            cars = cars.filter(price__range=(20000, 30000))
        elif price == '30000_40000':
            cars = cars.filter(price__range=(30000, 40000))
        elif price == 'over_40000':
            cars = cars.filter(price__gt=40000)
    
    # Get unique makes and models for dropdowns
    makes = Car.objects.filter(is_active=True).values_list('make', flat=True).distinct().order_by('make')
    models = Car.objects.filter(is_active=True).values_list('model', flat=True).distinct().order_by('model')
    
    # Pagination
    paginator = Paginator(cars, 6)
    page = request.GET.get('page', 1)
    
    try:
        cars_page = paginator.page(page)
    except PageNotAnInteger:
        cars_page = paginator.page(1)
    except EmptyPage:
        cars_page = paginator.page(paginator.num_pages)
    
    # Check if it's an AJAX request
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        # Return only the cars container HTML for AJAX requests
        context = {
            'cars': cars_page,
            'makes': makes,
            'models': models,
        }
        return render(request, 'core/cars_partial.html', context)
    
    # Full page request
    context = {
        'cars': cars_page,
        'makes': makes,
        'models': models,
    }
    
    return render(request, 'core/portfolio.html', context)


def contact_us(request):
    return render(request, 'core/contact.html')

# def dealer_details(request, dealer_id=None):
#     return render(request, 'core/portfolio-details.html')

from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Car, CarImage, Inquiry

def car_detail(request, slug):
    """Display car details page"""
    car = get_object_or_404(Car, slug=slug, is_active=True)
    
    # Increment view count
    car.views += 1
    car.save()
    
    # Get related cars (same make or category)
    related_cars = Car.objects.filter(
        is_active=True, 
        is_sold=False
    ).exclude(id=car.id).filter(
        Q(make=car.make) | Q(category=car.category)
    )[:3]
    
    # Get car images
    images = car.images.all().order_by('display_order')
    
    # Get features list
    features = car.get_features_list() if car.features else []
    
    context = {
        'car': car,
        'images': images,
        'related_cars': related_cars,
        'features': features,
    }
    
    return render(request, 'core/portfolio-details.html', context)

# def car_inquiry(request, slug):
#     """Handle car inquiry form"""
#     if request.method == 'POST':
#         car = get_object_or_404(Car, slug=slug, is_active=True)
        
#         name = request.POST.get('name')
#         email = request.POST.get('email')
#         phone = request.POST.get('phone')
#         message = request.POST.get('message')
#         privacy_policy = request.POST.get('privacy_policy') == 'on'
        
#         if not all([name, email, phone, message]):
#             messages.error(request, 'Please fill in all required fields.')
#             return redirect('car_detail', slug=slug)
        
#         if not privacy_policy:
#             messages.error(request, 'Please accept the privacy policy.')
#             return redirect('car_detail', slug=slug)
        
#         # Create inquiry
#         inquiry = Inquiry.objects.create(
#             car=car,
#             name=name,
#             email=email,
#             phone=phone,
#             message=message,
#             privacy_policy_accepted=privacy_policy
#         )
        
#         messages.success(request, 'Your inquiry has been sent successfully! We will contact you soon.')
#         return redirect('car_detail', slug=slug)
    
#     return redirect('car_detail', slug=slug)

@login_required
def add_to_wishlist(request, car_id=None):
    """Add car to wishlist"""
    car = get_object_or_404(Car, id=car_id, is_active=True)
    
    # Check if already in wishlist
    wishlist_item, created = Wishlist.objects.get_or_create(
        # user=request.user,
        car=car
    )
    
    if created:
        messages.success(request, f'{car} added to your wishlist')
    else:
        # Remove from wishlist if already exists (toggle)
        wishlist_item.delete()
        messages.info(request, f'{car} removed from your wishlist')
    
    return redirect(request.META.get('HTTP_REFERER', 'car_list'))





###########################################################################################

from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.contrib import messages
import threading

def car_inquiry(request, slug):
    """Handle car inquiry form and send email"""
    if request.method == 'POST':
        car = get_object_or_404(Car, slug=slug, is_active=True)
        
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        message = request.POST.get('message')
        privacy_policy = request.POST.get('privacy_policy') == 'on'
        
        # Validate form data
        if not all([name, email, phone, message]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('car_detail', slug=slug)
        
        if not privacy_policy:
            messages.error(request, 'Please accept the privacy policy.')
            return redirect('car_detail', slug=slug)
        
        # Create inquiry record
        inquiry = Inquiry.objects.create(
            car=car,
            name=name,
            email=email,
            phone=phone,
            message=message,
            privacy_policy_accepted=privacy_policy
        )
        
        # Send email in background thread
        send_inquiry_email_thread = threading.Thread(
            target=send_car_inquiry_email,
            args=(inquiry, car, request)
        )
        send_inquiry_email_thread.start()
        
        messages.success(request, 'Your inquiry has been sent successfully! We will contact you soon.')
        return redirect('car_detail', slug=slug)
    
    return redirect('car_detail', slug=slug)

def send_car_inquiry_email(inquiry, car, request):
    """Send email to dealer and copy to customer"""
    try:
        # Get dealer email or default contact email
        dealer_email = car.dealer.email if car.dealer and car.dealer.email else car.contact_email
        if not dealer_email:
            dealer_email = settings.DEFAULT_FROM_EMAIL
        
        # Customer email
        customer_email = inquiry.email
        
        # Build car URL directly
        car_url = request.build_absolute_uri(f'/cars/{car.slug}/')
        
         # Get car image URL
        car_image_url = None
        if car.images.exists():
            first_image = car.images.first()
            car_image_url = request.build_absolute_uri(first_image.image.url)
        else:
            # Fallback image
            car_image_url = request.build_absolute_uri('/static/assets/images/portfolio/05.webp')
        
        # Car details for email
        car_details = {
            'title': car.title,
            'year': car.year,
            'make': car.make,
            'model': car.model,
            'price': f"${car.price:,.0f}",
            'mileage': f"{car.mileage:,} miles",
            'fuel_type': car.get_fuel_type_display(),
            'transmission': car.get_transmission_display(),
            'color': car.color,
            'engine_size': car.engine_size,
            'horsepower': car.horsepower,
            'description': car.description[:200] + "..." if len(car.description) > 200 else car.description,
            'car_url': car_url,
            'image_url': car_image_url,  # Add this line
        }
        # Inquiry details
        inquiry_details = {
            'name': inquiry.name,
            'email': inquiry.email,
            'phone': inquiry.phone,
            'message': inquiry.message,
            'inquiry_date': inquiry.created_at.strftime("%B %d, %Y at %I:%M %p"),
        }
        
        # Context for email template
        context = {
            'car': car_details,
            'inquiry': inquiry_details,
            'site_name': getattr(settings, 'SITE_NAME', 'AutoVault'),
            'site_url': request.build_absolute_uri('/'),
            'DEFAULT_FROM_EMAIL': settings.DEFAULT_FROM_EMAIL,
        }
        
        # Try different template paths - adjust based on your actual structure
        template_paths = [
            'core/pages/email/car_inquiry.html',  # Based on your error
            'core/emails/car_inquiry.html',       # Original path
            'emails/car_inquiry.html',            # Alternative path
        ]
        
        html_content = None
        for template_path in template_paths:
            try:
                html_content = render_to_string(template_path, context)
                break
            except:
                continue
        
        if html_content is None:
            # Create a simple HTML email as fallback
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #ff6b35; color: white; padding: 20px; text-align: center; }}
                    .content {{ padding: 20px; background: #f8f9fa; }}
                    .car-info {{ background: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>New Car Inquiry</h1>
                        <p>A potential buyer is interested in your car listing</p>
                    </div>
                    <div class="content">
                        <div class="car-info">
                            <h2>{car.year} {car.make} {car.model}</h2>
                            <p><strong>Price:</strong> ${car.price:,.0f}</p>
                            <p><strong>Mileage:</strong> {car.mileage:,} miles</p>
                            <p><strong>View Car:</strong> <a href="{car_url}">{car_url}</a></p>
                        </div>
                        <h3>Buyer Information:</h3>
                        <p><strong>Name:</strong> {inquiry.name}</p>
                        <p><strong>Email:</strong> {inquiry.email}</p>
                        <p><strong>Phone:</strong> {inquiry.phone}</p>
                        <p><strong>Message:</strong> {inquiry.message}</p>
                    </div>
                </div>
            </body>
            </html>
            """
        
        text_content = strip_tags(html_content)
        
        # Email subject
        subject = f"New Car Inquiry: {car.year} {car.make} {car.model} - {inquiry.name}"
        
        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[dealer_email],
            reply_to=[inquiry.email],  # Set reply-to to customer's email
            cc=[inquiry.email],  # Send copy to customer
        )
        
        # Attach HTML version
        email.attach_alternative(html_content, "text/html")
        
        # Send email
        email.send(fail_silently=False)
        
        # Mark inquiry as email sent
        inquiry.email_sent = True
        inquiry.email_sent_at = timezone.now()
        inquiry.save()
        
        # Also send confirmation email to customer
        send_customer_confirmation_email(inquiry, car, request)
        
        return True
        
    except Exception as e:
        # Log the error but don't crash the app
        print(f"Error sending email: {str(e)}")
        import traceback
        traceback.print_exc()  # This will print the full traceback
        return False

def send_customer_confirmation_email(inquiry, car, request):
    """Send confirmation email to customer"""
    try:
        # Customer email
        customer_email = inquiry.email
        
        # Build car URL directly
        car_url = request.build_absolute_uri(f'/cars/{car.slug}/')
        
        # Car details
        car_details = {
            'title': car.title,
            'year': car.year,
            'make': car.make,
            'model': car.model,
            'price': f"${car.price:,.0f}",
            'car_url': car_url,
        }
        
        # Context for email template
        context = {
            'car': car_details,
            'inquiry': inquiry,
            'site_name': getattr(settings, 'SITE_NAME', 'AutoVault'),
            'site_url': request.build_absolute_uri('/'),
            'contact_email': settings.DEFAULT_FROM_EMAIL,
            'contact_phone': getattr(settings, 'CONTACT_PHONE', '+1-654-452-1505'),
        }
        
        # Try different template paths
        template_paths = [
            'core/pages/email/customer_confirmation.html',
            'core/emails/customer_confirmation.html',
            'emails/customer_confirmation.html',
        ]
        
        html_content = None
        for template_path in template_paths:
            try:
                html_content = render_to_string(template_path, context)
                break
            except:
                continue
        
        if html_content is None:
            # Create a simple HTML email as fallback
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #28a745; color: white; padding: 20px; text-align: center; }}
                    .content {{ padding: 20px; background: #f8f9fa; }}
                    .car-info {{ background: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Inquiry Confirmation</h1>
                        <p>Thank you for your interest in our car listing</p>
                    </div>
                    <div class="content">
                        <div class="car-info">
                            <h2>{car.year} {car.make} {car.model}</h2>
                            <p><strong>Price:</strong> ${car.price:,.0f}</p>
                            <p><strong>View Car:</strong> <a href="{car_url}">{car_url}</a></p>
                        </div>
                        <h3>Your Inquiry Details:</h3>
                        <p><strong>Name:</strong> {inquiry.name}</p>
                        <p><strong>Email:</strong> {inquiry.email}</p>
                        <p><strong>Phone:</strong> {inquiry.phone}</p>
                        <p><strong>Message:</strong> {inquiry.message}</p>
                        <p>The dealer has been notified and will contact you soon.</p>
                    </div>
                </div>
            </body>
            </html>
            """
        
        text_content = strip_tags(html_content)
        
        # Email subject
        subject = f"Your Inquiry for {car.year} {car.make} {car.model} has been received"
        
        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[customer_email],
        )
        
        # Attach HTML version
        email.attach_alternative(html_content, "text/html")
        
        # Send email
        email.send(fail_silently=False)
        
        return True
        
    except Exception as e:
        print(f"Error sending confirmation email: {str(e)}")
        import traceback
        traceback.print_exc()
        return False