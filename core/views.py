from django.shortcuts import render

# Create your views here.

def home(request):
    return render(request, 'core/home.html')


def car_list(request):
    return render(request, 'core/car-list.html')