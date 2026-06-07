from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/',    auth_views.LoginView.as_view(
                          template_name='registration/login.html'), name='login'),
    path('logout/',   views.logout_view, name='logout'),

    # Home
    path('', views.home, name='home'),

    # Lost Items
    path('lost/',                 views.lost_list,   name='lost_list'),
    path('lost/post/',            views.post_lost,   name='post_lost'),
    path('lost/<int:pk>/',        views.lost_detail, name='lost_detail'),
    path('lost/<int:pk>/edit/',   views.edit_lost,   name='edit_lost'),
    path('lost/<int:pk>/delete/', views.delete_lost, name='delete_lost'),

    # Found Items
    path('found/',                 views.found_list,   name='found_list'),
    path('found/post/',            views.post_found,   name='post_found'),
    path('found/<int:pk>/',        views.found_detail, name='found_detail'),
    path('found/<int:pk>/edit/',   views.edit_found,   name='edit_found'),
    path('found/<int:pk>/delete/', views.delete_found, name='delete_found'),

    # Claims
    path('claim/<str:item_type>/<int:pk>/', views.claim_item,          name='claim_item'),
    path('claim/<int:pk>/<str:action>/',    views.update_claim_status, name='update_claim_status'),

    # Dashboard
    path('my-items/', views.my_items, name='my_items'),
]
