from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Phone, CartItem, Order, OrderItem
from .forms import RegisterForm
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def home(request):
    brand = request.GET.get('brand')
    if brand and brand != 'All':
        phones = Phone.objects.filter(brand=brand)
    else:
        phones = Phone.objects.all()

    brands = Phone.objects.values_list('brand', flat=True).distinct()
    return render(request, 'home.html', {'phones': phones, 'brands': brands, 'selected_brand': brand})

@login_required
def add_to_cart(request, phone_id):
    if not request.user.is_authenticated:
        return redirect('login')

    phone = get_object_or_404(Phone, id=phone_id)

    if phone.quantity <= 0:
        messages.error(request, "Sorry, this phone is out of stock.")
        return redirect('home')  

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user, phone=phone,
        defaults={'quantity': 1}
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, "Added to cart.")
    return redirect('cart')  


@login_required
def cart(request):
    items = CartItem.objects.filter(user=request.user)
    total = sum(item.phone.price * item.quantity for item in items)
    return render(request, 'cart.html', {'items': items, 'total': total})

@login_required
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if cart_items:
        total = sum(item.phone.price * item.quantity for item in cart_items)
        order = Order.objects.create(user=request.user, total_price=total)
        for item in cart_items:
            OrderItem.objects.create(order=order, phone=item.phone, quantity=item.quantity)
        cart_items.delete()
        return redirect('ticket', order_id=order.id)
    return redirect('cart')

@login_required
def ticket(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'ticket.html', {'order': order})

@staff_member_required
def approve_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if not order.is_approved:
        for item in order.items.all():
            phone = item.phone
            if phone.quantity >= item.quantity:
                phone.quantity -= item.quantity
                phone.save()
        order.is_approved = True
        order.save()
    return redirect('admin_orders')

@staff_member_required
def admin_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'admin_orders.html', {'orders': orders})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order_history.html', {'orders': orders})