
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout

from .models import Category, Product, Cart, Wishlist, Order, Review


def home(request):

    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(
            name__icontains=query
        )
    else:
        products = Product.objects.all()

    return render(
        request,
        'home.html',
        {
            'products': products
        }
    )


def product_detail(request, id):

    product = get_object_or_404(
        Product,
        id=id
    )

    related_products = Product.objects.exclude(
        id=id
    )[:4]

    reviews = Review.objects.filter(
        product=product
    ).order_by('-created_at')

    return render(
        request,
        'product_detail.html',
        {
            'product': product,
            'related_products': related_products,
            'reviews': reviews
        }
    )


def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect('/login/')

    return render(request, 'register.html')


def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('/')

    return render(request, 'login.html')


def user_logout(request):

    logout(request)

    return redirect('/')


def profile(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    return render(
        request,
        'profile.html'
    )


def add_to_cart(request, product_id):

    if not request.user.is_authenticated:
        return redirect('/login/')

    product = Product.objects.get(id=product_id)

    cart_item = Cart.objects.filter(
        user=request.user,
        product=product
    ).first()

    if cart_item:
        cart_item.quantity += 1
        cart_item.save()
    else:
        Cart.objects.create(
            user=request.user,
            product=product,
            quantity=1
        )

    return redirect('/cart/')


def cart(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    cart_items = Cart.objects.filter(
        user=request.user
    )

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    return render(
        request,
        'cart.html',
        {
            'cart_items': cart_items,
            'total': total
        }
    )


def remove_from_cart(request, cart_id):

    cart_item = Cart.objects.get(id=cart_id)

    cart_item.delete()

    return redirect('/cart/')


def checkout(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    cart_items = Cart.objects.filter(
        user=request.user
    )

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    return render(
        request,
        'checkout.html',
        {
            'cart_items': cart_items,
            'total': total
        }
    )


def add_to_wishlist(request, product_id):

    if not request.user.is_authenticated:
        return redirect('/login/')

    product = Product.objects.get(id=product_id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    return redirect('/wishlist/')


def wishlist(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    )

    return render(
        request,
        'wishlist.html',
        {
            'wishlist_items': wishlist_items
        }
    )


def place_order(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    cart_items = Cart.objects.filter(
        user=request.user
    )

    for item in cart_items:

        Order.objects.create(
            user=request.user,
            product=item.product,
            quantity=item.quantity,
            total_price=item.product.price * item.quantity
        )

    cart_items.delete()

    return redirect('/orders/')


def orders(request):

    if not request.user.is_authenticated:
        return redirect('/login/')

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-order_date')

    return render(
        request,
        'orders.html',
        {
            'orders': orders
        }
    )


def add_review(request, product_id):

    if not request.user.is_authenticated:
        return redirect('/login/')

    if request.method == "POST":

        product = Product.objects.get(
            id=product_id
        )

        rating = request.POST.get('rating')

        comment = request.POST.get('comment')

        Review.objects.create(
            product=product,
            user=request.user,
            rating=rating,
            comment=comment
        )

    return redirect(f'/product/{product_id}/')


def admin_dashboard(request):

    total_products = Product.objects.count()

    total_orders = Order.objects.count()

    total_users = User.objects.count()

    total_revenue = 0

    orders = Order.objects.all()

    for order in orders:
        total_revenue += order.total_price

    return render(
        request,
        'admin_dashboard.html',
        {
            'total_products': total_products,
            'total_orders': total_orders,
            'total_users': total_users,
            'total_revenue': total_revenue
        }
    )
def category_products(request, category_id):
    
    category = Category.objects.get(
        id=category_id
    )

    products = Product.objects.filter(
        category=category
    )

    return render(
        request,
        'category.html',
        {
            'category': category,
            'products': products
        }
    )


def buy_now(request, product_id):
    if not request.user.is_authenticated:
        return redirect('/login/')

    product = Product.objects.get(
        id=product_id
    )

    return render(
        request,
        'buy_now.html',
        {
            'product': product
        }
    )

