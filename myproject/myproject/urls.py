"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp import views

from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('admin/', admin.site.urls),
    path('index',views.index),
    path('register',views.register),
    path('login',views.login),
    path('forgot',views.forgot_password,name="forgot"),
    path('reset/<token>',views.reset_password,name='reset_password'),
    path('adminpage',views.adminpage),
    path('userpage',views.userpage),
    path('add_dresses',views.add_dresses),
    path('bride_dresses',views.bride_dresses),
    path('groom_dresses',views.groom_dresses),
    path('admin_view_bridedress',views.admin_view_bridedress),
    path('admin_view_groomdress',views.admin_view_groomdress),
    path('update_dresses/<int:id>',views.update_dresses),
    path('delete_dresses/<int:id>',views.delete_dresses),
    path('user_details',views.user_details),
    path('add_wishlist/<int:pid>',views.add_wishlist),
    path('view_wishlist',views.view_wishlist),
    path('remove_wishlist/<int:id>',views.remove_wishlist),
    path('dress_search',views.dress_search),
    path('add_to_cart/<int:id>',views.add_to_cart),
    path('view_cart',views.view_cart),
    path('booking/<int:id>',views.booking),
    path('remove_viewcart/<int:id>',views.remove_viewcart),
    path('check_availability/<int:id>',views.check_availability),
    path('user_booking',views.user_booking),
    path('checkout',views.checkout),
    path('place_order',views.place_order),
    path('logout',views.logout),
    path('payment_success',views.payment_success),
    path('admin_order',views.admin_order),
    path('admin_order_details/<int:id>/',views.admin_order_details,name='admin_order_details'),
    path('admin_booking_list',views.admin_booking_list),
    path('update_booking_status/<int:id>',views.update_booking_status),
    path('profile',views.profile),
    path('update_order_status/<int:id>/', views.update_order_status, name='update_order_status'),
    path('update_payment_status/<int:id>/', views.update_payment_status, name='update_payment_status'),
    path('payment_history', views.payment_history, name='payment_history'),
    path('dress_search',views.dress_search),
    path('search_dress',views.search_dress),
    path('request_return/<int:booking_id>/', views.request_return, name='request_return'),
    path('admin/return/<int:id>/', views.process_return, name='process_return'),
    path('returns_process/<int:id>/', views.process_return, name='process_return'),
    path('update_booking_status/<int:id>/', views.update_booking_status, name='update_booking_status'),
    path('mark-fine-paid/<int:id>/', views.mark_fine_paid, name='mark_fine_paid'),
    path('return_requests_list',views.return_requests_list),
    path('adminview_process_return',views.adminview_process_return),
    path('returns/', views.admin_return_list, name='admin_return_list'),  # ✅ correct
    path('returns_process/<int:id>/', views.process_return, name='process_return'),
    path('admin_return_list',views.admin_return_list),
    path('edit_profile',views.edit_profile),
    path('about/',views.about,name='about'),
    path('services',views.services),
    path('collections',views.collections),
    path('contacts',views.contacts),
]


if settings.DEBUG:
    urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
