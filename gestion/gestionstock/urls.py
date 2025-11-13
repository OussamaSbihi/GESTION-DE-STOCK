from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('cart/', views.cart, name='cart'),
    path('add-to-cart/<int:phone_id>/', views.add_to_cart, name='add_to_cart'),
    path('place-order/', views.place_order, name='place_order'),
    path('ticket/<int:order_id>/', views.ticket, name='ticket'),
    path('admin/orders/', views.admin_orders, name='admin_orders'),
    path('admin/approve/<int:order_id>/', views.approve_order, name='approve_order'),
    path('my-orders/', views.order_history, name='order_history'),
    
]
