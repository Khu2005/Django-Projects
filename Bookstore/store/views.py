from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import Book,Cart


def register(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists'})

        User.objects.create_user(username=username, password=password)
        return redirect('login')

    return render(request, 'register.html')


def user_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('book_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})

    return render(request, 'login.html')

def book_list(request):
    books = Book.objects.all()
    return render(request, 'book_list.html', {'books': books})

@login_required
def add_to_cart(request, book_id):
    book = Book.objects.get(id=book_id)
    print("User:", request.user)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        book=book
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('book_list')
#print("User:", request.user)

@login_required
def view_cart(request):
    items = Cart.objects.filter(user=request.user)
    return render(request, 'cart.html', {'items': items})

from .models import Order

@login_required
def place_order(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return render(request, 'cart.html', {'error': 'Cart is empty'})

    total = 0
    for item in cart_items:
        total += item.book.price * item.quantity

    order = Order.objects.create(
        user=request.user,
        total_price=total
    )

    for item in cart_items:
        order.books.add(item.book)

    cart_items.delete()

    return render(request, 'success.html', {'total': total})
print("Place order function called")


# Create your views here.
