from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.contrib import messages

from .forms import RegisterForm, PGForm, RestaurantForm, ReviewForm
from .models import PG, Restaurant, Review, PGImage, RestaurantImage, CustomUser


# -----------------------------------
# REGISTER (FIXED PASSWORD HASHING)
# -----------------------------------
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)                      # ⛔ don't save yet
            raw_password = form.cleaned_data['password']        # get raw password
            user.set_password(raw_password)                     # ✔ hash password
            user.save()                                         # now save
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'foodreview/register.html', {'form': form})


# -----------------------------------
# LOGIN
# -----------------------------------
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password")
        else:
            messages.error(request, "Invalid username or password")
    else:
        form = AuthenticationForm()
    return render(request, 'foodreview/login.html', {'form': form})


# -----------------------------------
# LOGOUT
# -----------------------------------
def logout_view(request):
    logout(request)
    return redirect('login')


# -----------------------------------
# HOME PAGE
# -----------------------------------
def home_view(request):
    pgs = PG.objects.order_by('-rating')[:6]
    restaurants = Restaurant.objects.order_by('-rating')[:6]
    return render(request, 'foodreview/home.html', {
        "pgs": pgs,
        "restaurants": restaurants,
    })


# -----------------------------------
# ADD PG
# -----------------------------------
@login_required
def add_pg_view(request):
    if request.method == 'POST':
        form = PGForm(request.POST, request.FILES)
        files = request.FILES.getlist('images')
        if form.is_valid():
            pg = form.save()
            for f in files:
                PGImage.objects.create(pg=pg, image=f)
            return redirect('home')
    else:
        form = PGForm()
    return render(request, 'foodreview/add_pg.html', {"form": form})


# -----------------------------------
# ADD RESTAURANT
# -----------------------------------
@login_required
def add_restaurant_view(request):
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES)
        files = request.FILES.getlist('images')
        if form.is_valid():
            restaurant = form.save()
            for f in files:
                RestaurantImage.objects.create(restaurant=restaurant, image=f)
            return redirect('home')
    else:
        form = RestaurantForm()
    return render(request, 'foodreview/add_restaurant.html', {"form": form})


# -----------------------------------
# PG DETAILS + REVIEWS + BACK BUTTON FIX
# -----------------------------------
def pg_detail_view(request, pk):
    pg = get_object_or_404(PG, pk=pk)
    reviews = Review.objects.filter(pg=pg)
    images = pg.images.all()

    previous_url = request.META.get('HTTP_REFERER', '/pgs/')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        form = ReviewForm(request.POST)
        if form.is_valid():
            new_review = form.save(commit=False)
            new_review.user = request.user
            new_review.pg = pg
            new_review.save()
            return redirect('pg_detail', pk=pk)
    else:
        form = ReviewForm()

    return render(request, 'foodreview/pg_detail.html', {
        "pg": pg,
        "reviews": reviews,
        "form": form,
        "images": images,
        "previous_url": previous_url
    })


# -----------------------------------
# RESTAURANT DETAILS
# -----------------------------------
def restaurant_detail_view(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    reviews = Review.objects.filter(restaurant=restaurant)
    images = restaurant.images.all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        form = ReviewForm(request.POST)
        if form.is_valid():
            new_review = form.save(commit=False)
            new_review.user = request.user
            new_review.restaurant = restaurant
            new_review.save()
            return redirect('restaurant_detail', pk=pk)
    else:
        form = ReviewForm()

    return render(request, 'foodreview/restaurant_detail.html', {
        "restaurant": restaurant,
        "reviews": reviews,
        "form": form,
        "images": images
    })


# -----------------------------------
# SEARCH
# -----------------------------------
def search_view(request):
    query = request.GET.get('q', '')
    pg_type = request.GET.get('type', '')

    pg_results = PG.objects.filter(name__icontains=query)

    if pg_type in ['boys', 'girls', 'unisex']:
        pg_results = pg_results.filter(pg_type=pg_type)

    restaurant_results = Restaurant.objects.filter(name__icontains=query)

    return render(request, 'foodreview/search.html', {
        "query": query,
        "pg_type": pg_type,
        "pg_results": pg_results,
        "restaurant_results": restaurant_results
    })


# -----------------------------------
# PG LIST (With Avg Rating)
# -----------------------------------
def pg_list(request):
    pg_type = request.GET.get('type')
    max_price = request.GET.get('price')
    rating_input = request.GET.get('rating')

    pgs = PG.objects.annotate(avg_rating=Avg('review__rating'))

    if pg_type in ['boys', 'girls', 'unisex']:
        pgs = pgs.filter(pg_type=pg_type)

    if max_price:
        pgs = pgs.filter(price__lte=max_price)

    if rating_input:
        try:
            rating = float(rating_input)
            pgs = pgs.filter(avg_rating__gte=rating)
        except:
            pass

    pgs = pgs.order_by('-avg_rating')

    return render(request, 'foodreview/pg_list.html', {
        'pgs': pgs,
        'type': pg_type,
        'price': max_price,
        'rating': rating_input
    })


# -----------------------------------
# RESTAURANT LIST
# -----------------------------------
def restaurant_list(request):
    rating = request.GET.get("rating")
    restaurants = Restaurant.objects.all().order_by('-rating')

    if rating:
        try:
            rating = float(rating)
            restaurants = restaurants.filter(
                rating__gte=rating,
                rating__lt=rating + 1
            )
        except:
            pass

    return render(request, "foodreview/restaurant_list.html", {
        "restaurants": restaurants,
        "rating": rating,
    })


# -----------------------------------
# ABOUT US
# -----------------------------------
def about_us_view(request):
    return render(request, 'foodreview/about_us.html')


# -----------------------------------
# DELETE REVIEW
# -----------------------------------
@login_required
def delete_review_view(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    
    if review.pg:
        redirect_url = 'pg_detail'
        pk = review.pg.id
    elif review.restaurant:
        redirect_url = 'restaurant_detail'
        pk = review.restaurant.id
    else:
        return redirect('home')

    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted successfully!")
        return redirect(redirect_url, pk=pk)
    
    return redirect('home')


# -----------------------------------
# USER PROFILE
# -----------------------------------
@login_required
def user_profile(request):
    user = request.user  # Use CustomUser directly

    pg_reviews = Review.objects.filter(user=user, pg__isnull=False)
    restaurant_reviews = Review.objects.filter(user=user, restaurant__isnull=False)

    context = {
        "profile": user,
        "pg_reviews": pg_reviews,
        "restaurant_reviews": restaurant_reviews,
    }

    return render(request, 'foodreview/user_profile.html', context)
