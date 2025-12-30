from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    # path('cars/', views.car_list, name='car_list'),/
    path('contact-us/', views.contact_us, name='contact_us'),
    # path('car-details/', views.dealer_details, name='dealer_details'),


    path('cars/', views.car_list, name='car_list'),
    path('cars/<slug:slug>/', views.car_detail, name='car_detail'),
    path('wishlist/add/<int:car_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('cars/<slug:slug>/inquiry/', views.car_inquiry, name='car_inquiry'),
    
]