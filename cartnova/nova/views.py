from .models import *
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from django.db.models import Sum
from django.utils.crypto import get_random_string

    
def home(request):

    category = Category.objects.filter(status=False)
    products = Product.objects.filter(status=False,trending=True)
    brands = Brand.objects.filter(status=False)

    context = {
        "category": category,
        "products": products,
        "brands": brands,
    }

    return render(request, "pages/index.html", context)


def collections(request):
    category = Category.objects.filter(status=False)

    return render(request, "pages/collections.html", {
        "category": category
    })


def collectionsview(request, name):

    print("URL Name =", name)

    category = get_object_or_404(
        Category,
        name__iexact=name
    )

    products = Product.objects.filter(
        category=category
    )

    print("Products =", products.count())

    return render(
        request,
        "pages/products/index.html",
        {
            "products": products,
            "category_name": category.name
        }
    )

def product_details(request, id):
    product = get_object_or_404(Product, id=id)

    related_products = Product.objects.filter(
        category=product.category,
        status=False).exclude(id=id)[:4]

    product_images = ProductImage.objects.filter(product=product)


    average_rating = Review.objects.filter(
    product=product).aggregate(
    Avg("rating"))

    review_count = Review.objects.filter(
    product=product).count()

    context = {

    "product": product,

    "related_products": related_products,

    "product_images": product_images,

    "average_rating": average_rating,

    "review_count": review_count,

    }

    return render(request, "pages/products/product_details.html", context)


def add_to_cart(request, id):

    qty = int(request.POST.get("quantity", 1))

    product = get_object_or_404(Product, id=id)

    # Stock check
    if product.stock <= 0:
        messages.error(request, "Product Out Of Stock")
        return redirect("product_details", id=id)

    cart, created = Cart.objects.get_or_create(
        user=request.user,
        defaults={
            "total_items": 0,
            "total_amount": 0,
            "created_by": request.user.username
        }
    )

    # Check if product already exists in cart
    cart_item = CartItem.objects.filter(
    cart=cart,
    product=product
    ).first()

    if cart_item:
        cart_item.quantity += qty
        cart_item.subtotal = cart_item.quantity * cart_item.price
        cart_item.save()

        cart.total_amount = sum(
           item.subtotal for item in CartItem.objects.filter(cart=cart)
        )
        cart.save()

        messages.success(request, "Cart Updated")
        return redirect("cart")

    CartItem.objects.create(
        cart=cart,
        product=product,
        quantity=qty,
        price=product.selling_price,
        subtotal=product.selling_price * qty,
        created_by=request.user.username
    )

    cart.total_items = CartItem.objects.filter(cart=cart).count()

    cart.total_amount = sum(
      item.subtotal for item in CartItem.objects.filter(cart=cart)
    )

    cart.save()

    messages.success(request, "Product Added To Cart")

    return redirect("cart")

def order_success(request, id):

    order = get_object_or_404(Order, id=id)

    return render(
        request,
        "pages/order_success.html",
        {"order": order}
    )

def cart(request):

    cart = Cart.objects.filter(user=request.user).first()

    cart_items = []

    if cart:
        cart_items = CartItem.objects.filter(cart=cart)

    context = {
        "cart": cart,
        "cart_items": cart_items
    }

    return render(request, "pages/cart.html", context)

def remove_cart(request, id):

    item = get_object_or_404(CartItem, id=id)

    cart = item.cart

    item.delete()

    cart.total_items = CartItem.objects.filter(cart=cart).count()

    cart.total_amount = sum(
        i.subtotal for i in CartItem.objects.filter(cart=cart)
    )

    cart.save()

    messages.success(request, "Product Removed From Cart")

    return redirect("cart")

def logout_page(request):
    logout(request)
    messages.success(request, "Logged Out Successfully")
    return redirect("/")
 
 
def login_page(request):
  if request.user.is_authenticated:
    return redirect("/")
  else:
    if request.method=='POST':
    #   name=request.POST['username']
    #   pwd=request.POST.get('password')
      user=authenticate(request,username=request.POST['username'],
                        password=request.POST['password'])
      if user is not None:
        login(request,user)
        messages.success(request,"Logged in Successfully")
        return redirect("/")
      else:
        messages.error(request,"Invalid User Name or Password")
        return redirect("/login")
    return render(request,"pages/login.html")
 
def register(request):
    if request.method == "POST":

        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirm = request.POST["password2"]

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect("register2")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register2")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("register2")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration Successful. Please Login.")
        return redirect("login2")

    return render(request, "pages/register.html")


def increase_qty(request, id):

    cart_item = get_object_or_404(CartItem, id=id)

    cart_item.quantity += 1
    cart_item.subtotal = cart_item.quantity * cart_item.price
    cart_item.save()

    cart = cart_item.cart
    cart.total_amount = sum(item.subtotal for item in CartItem.objects.filter(cart=cart))
    cart.save()

    return redirect("cart")


def decrease_qty(request, id):

    cart_item = get_object_or_404(CartItem, id=id)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.subtotal = cart_item.quantity * cart_item.price
        cart_item.save()

    cart = cart_item.cart
    cart.total_amount = sum(item.subtotal for item in CartItem.objects.filter(cart=cart))
    cart.save()

    return redirect("cart")


def add_to_wishlist(request, id):

    product = get_object_or_404(Product, id=id)

    if Wishlist.objects.filter(user=request.user, product=product).exists():

        messages.warning(request, "Product Already In Wishlist")

    else:

        Wishlist.objects.create(
            user=request.user,
            product=product,
            created_by=request.user.username
        )

        messages.success(request, "Product Added To Wishlist")

    return redirect("wishlist")


def wishlist(request):

    wishlist_items = Wishlist.objects.filter(user=request.user)

    context = {
        "wishlist_items": wishlist_items
    }

    return render(request, "pages/wishlist.html", context)


def remove_wishlist(request, id):

    item = get_object_or_404(
        Wishlist,
        id=id,
        user=request.user
    )

    item.delete()

    messages.success(request, "Removed From Wishlist")

    return redirect("wishlist")


def address(request):

    addresses = Address.objects.filter(user=request.user)

    context = {
        "addresses": addresses
    }

    return render(request, "pages/address.html", context)


def add_address(request):

    if request.method == "POST":

        Address.objects.create(

            user=request.user,

            full_name=request.POST["full_name"],
            phone_number=request.POST["phone_number"],
            house_number=request.POST["house_number"],
            street=request.POST["street"],
            area=request.POST["area"],
            city=request.POST["city"],
            district=request.POST["district"],
            state=request.POST["state"],
            country=request.POST["country"],
            pincode=request.POST["pincode"],
            landmark=request.POST.get("landmark"),
            address_type=request.POST["address_type"],
            is_default=False

        )

        messages.success(request, "Address Added Successfully")

        return redirect("checkout")   # illa "cart"

    return render(request, "pages/add_address.html")


def checkout(request):

    cart = Cart.objects.filter(user=request.user).first()

    cart_items = CartItem.objects.filter(cart=cart)

    addresses = Address.objects.filter(user=request.user)

    context = {
        "cart": cart,
        "cart_items": cart_items,
        "addresses": addresses
    }

    return render(request, "pages/checkout.html", context)


def place_order(request):

    if request.method == "POST":

        address_id = request.POST.get("address")
        payment_method = request.POST.get("payment_method")

        address = get_object_or_404(
            Address,
            id=address_id,
            user=request.user
        )

        cart = get_object_or_404(
            Cart,
            user=request.user
        )

        cart_items = CartItem.objects.filter(cart=cart)

        if not cart_items.exists():
            messages.error(request, "Your Cart is Empty")
            return redirect("cart")

        order = Order.objects.create(
            user=request.user,
            address=address,
            order_number="ORD" + get_random_string(8).upper(),
            total_amount=cart.total_amount,
            order_status="Pending",
            payment_method=payment_method,
            payment_status="Pending",
            created_by=request.user.username
        )

        for item in cart_items:

            if item.quantity > item.product.stock:

                messages.error(
                    request,
                    f"{item.product.product_name} has only {item.product.stock} items left."
                )

                return redirect("cart")

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                product_price=item.price,
                subtotal=item.subtotal,
                created_by=request.user.username
            )

            product = item.product

            product.stock -= item.quantity

            product.save()

        cart_items.delete()

        cart.total_items = 0
        cart.total_amount = 0
        cart.save()

        # messages.success(request, "Order Placed Successfully")

        return redirect("order_success", id=order.id)

    return redirect("checkout")


def my_orders(request):

    orders = Order.objects.filter(user=request.user).order_by("-id")

    context = {
        "orders": orders
    }

    return render(request, "pages/my_orders.html", context)


def order_details(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    order_items = OrderItem.objects.filter(order=order)

    context = {
        "order": order,
        "order_items": order_items
    }

    return render(request, "pages/order_details.html", context)


def cancel_order(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    if order.order_status == "Pending":

        order.order_status = "Cancelled"
        order.save()

        order_items = OrderItem.objects.filter(order=order)

        for item in order_items:

            product = item.product

            product.stock += item.quantity

            product.save()

        messages.success(request, "Order Cancelled Successfully")

    else:

        messages.error(request, "This Order Cannot Be Cancelled")

    return redirect("my_orders")
    

def profile(request):

    if request.method == "POST":

        user = request.user

        user.first_name = request.POST["first_name"]
        user.last_name = request.POST["last_name"]
        user.email = request.POST["email"]

        user.save()

        messages.success(request, "Profile Updated Successfully")

        return redirect("profile")

    return render(request, "pages/profile.html")


def change_password(request):

    if request.method == "POST":

        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(request, user)

            messages.success(request, "Password Changed Successfully")

            return redirect("profile")

        else:

            messages.error(request, "Please Correct The Errors")

    else:

        form = PasswordChangeForm(request.user)

    return render(request, "pages/change_password.html", {"form": form})


def add_review(request, id):

    product = get_object_or_404(Product, id=id)

    if request.method == "POST":

        Review.objects.create(
            user=request.user,
            product=product,
            rating=request.POST["rating"],
            review=request.POST["review"]
        )

        messages.success(request, "Review Added Successfully")

    return redirect("product_details", id=id)


def search(request):

    query = request.GET.get("q")

    products = Product.objects.filter(
        product_name__icontains=query,
        status=False
    )

    context = {

        "query": query,

        "products": products

    }

    return render(request, "pages/search.html", context)


def dashboard(request):

    if not request.user.is_superuser:

        return redirect("home")

    total_products = Product.objects.count()

    total_categories = Category.objects.count()

    total_orders = Order.objects.count()

    total_users = User.objects.count()

    revenue = Order.objects.filter(
        order_status="Delivered"
    ).aggregate(
        Sum("total_amount")
    )

    context = {

        "total_products": total_products,

        "total_categories": total_categories,

        "total_orders": total_orders,

        "total_users": total_users,

        "revenue": revenue

    }

    return render(request, "pages/dashboard.html", context)