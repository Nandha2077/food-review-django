from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Home
    path('home/', views.home_view, name='home'),

    # Add PG & Restaurant (Admin Forms)
    path('add-pg/', views.add_pg_view, name='add_pg'),
    path('add-restaurant/', views.add_restaurant_view, name='add_restaurant'),

    # Listing Pages
    path('pgs/', views.pg_list, name='pg_list'),
    path('restaurants/', views.restaurant_list, name='restaurant_list'),

    # Detail Pages
    path('pg/<int:pk>/', views.pg_detail_view, name='pg_detail'),
    path('restaurant/<int:pk>/', views.restaurant_detail_view, name='restaurant_detail'),

    # Search
    path('search/', views.search_view, name='search'),

    # Delete Reviews
    path('review/delete/<int:review_id>/', views.delete_review_view, name='delete_review'),

    # ----------------------------
    # USER PROFILE
    # ----------------------------
    path('profile/', views.user_profile, name='user_profile'),
]
