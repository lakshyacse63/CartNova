from django.db import models
from django.contrib.auth.models import User
from django.db.models import DecimalField
import datetime
import os

# Create your models here.

class Category(models.Model):
    name=models.CharField(max_length=150)
    image=models.ImageField(upload_to="category")
    description=models.TextField(max_length=200)
    status=models.BooleanField(default=False,help_text="0-show,1-Hidden")
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    created_by=models.CharField(max_length=150)
    updated_by=models.CharField(max_length=100,null=True,blank=True)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name=models.CharField(max_length=150)
    logo=models.ImageField(upload_to="brand")
    description=models.TextField(max_length=200)
    status=models.BooleanField(default=False,help_text="0-show,1-Hidden")
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    created_by=models.CharField(max_length=150)
    updated_by=models.CharField(max_length=100,null=True,blank=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    category=models.ForeignKey(Category,on_delete=models.CASCADE)
    brand=models.ForeignKey(Brand,on_delete=models.CASCADE)
    product_name=models.CharField(max_length=150)
    product_image=models.ImageField(upload_to="products")
    description=models.TextField(max_length=200)
    original_price=DecimalField(max_digits=10, decimal_places=2)
    selling_price=DecimalField(max_digits=10, decimal_places=2)
    discount=models.PositiveIntegerField()
    stock=models.PositiveIntegerField()
    status=models.BooleanField(default=False,help_text="0-show,1-Hidden")
    trending = models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    created_by=models.CharField(max_length=150)
    updated_by=models.CharField(max_length=100,null=True,blank=True)

    def __str__(self):
        return self.product_name

class ProductImage(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    image=models.ImageField(upload_to="product_image")
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.product_name} Image"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    profile_image = models.ImageField(upload_to="profile", null=True, blank=True)
    gender = models.CharField(max_length=10)
    date_of_birth = models.DateField(null=True, blank=True)
    status = models.BooleanField(default=True, help_text="0-show, 1-Hidden")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=150)
    updated_by = models.CharField(max_length=150, null=True, blank=True)
    
    def __str__(self):
        return self.user.username

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    house_number = models.CharField(max_length=100)
    street = models.CharField(max_length=150)
    area = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    landmark = models.CharField(max_length=150,null=True,blank=True)
    address_type = models.CharField(max_length=20)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return '{} - {}'.format(self.full_name,self.city)

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    total_items = models.PositiveIntegerField(default=0)

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=100, default="System")
    updated_by = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.user.username      

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(max_digits=10, decimal_places=2)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by = models.CharField(max_length=100, default="System")
    updated_by = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.product.product_name

class Wishlist(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100,null = True,blank=True)

    def __str__(self):
        return self.product.product_name



class Order(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    address = models.ForeignKey(Address,on_delete=models.CASCADE)
    order_number = models.CharField(max_length=100)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    order_status = models.CharField(max_length=50)
    payment_method = models.CharField(max_length=30, default="Cash on Delivery")
    payment_status = models.CharField(max_length=30, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.order_number

class OrderItem(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    product_price = models.DecimalField(max_digits=10,decimal_places=2)
    subtotal = models.DecimalField(max_digits=10,decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100,null = True,blank=True)
    
    def __str__(self):
        return self.product.product_name

class Review(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()
    review = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=100)
    updated_by = models.CharField(max_length=100,null = True,blank=True)

    def __str__(self):
        return self.product.product_name










    
    

