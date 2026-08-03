from django.db import models

# Create your models here.

class user_register(models.Model):
    name = models.CharField(max_length=20)
    email = models.CharField(max_length=50)
    phonenumber = models.CharField(max_length=10)
    username = models.CharField(max_length=20)
    password = models.CharField(max_length=10)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)

class PasswordReset(models.Model):
    user=models.ForeignKey(user_register,on_delete=models.CASCADE)
    #security
    token=models.CharField(max_length=4)

class add_size(models.Model):
    SIZE_CHOICES = [
        ('XS', 'XS'),
        ('S', 'S'),
        ('M', 'M'),
        ('L', 'L'),
        ('XL', 'XL'),
        ('XXL','XXL'),
    ]

    size = models.CharField(max_length=3, choices=SIZE_CHOICES, unique=True)

class Dress(models.Model):
    CATEGORY_CHOICES = [
        ('Bridal', 'Bridal Wear'),
        ('Groom', 'Groom Wear'),
    ]

    dressname = models.CharField(max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    size = models.ManyToManyField(add_size)
    color = models.CharField(max_length=50)
    rent_price = models.IntegerField()
    security_deposit = models.PositiveIntegerField(default=0)
    image = models.ImageField()
    highlights = models.TextField()
    available = models.BooleanField(default=True)

class wishlist(models.Model):
    user_details = models.ForeignKey(user_register, on_delete=models.CASCADE)
    dress_details = models.ForeignKey(Dress, on_delete=models.CASCADE)


class cart(models.Model):
    user_details = models.ForeignKey(user_register, on_delete=models.CASCADE)
    dress_details = models.ForeignKey(Dress, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    def get_rent_total(self):
        return self.quantity * self.dress_details.rent_price

    def get_security_total(self):
        return self.quantity * self.dress_details.security_deposit

    def get_grand_total(self):
        return self.get_rent_total() + self.get_security_total()

class Order(models.Model):

    PAYMENT_CHOICES = [
        ('UPI', 'UPI'),
        ('Cash', 'Cash on Delivery'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Refunded','Refunded')
    ]

    STATUS_CHOICES = [
        ('Booked', 'Booked'),
        ('On the Way', 'On the Way'),
        ('Delivered', 'Delivered'),
        ('Returned', 'Returned'),
        ('Cancelled', 'Cancelled'),
    ]

    user_details = models.ForeignKey(user_register, on_delete=models.CASCADE)
    address = models.TextField()

    rent_amount = models.IntegerField(default=0)
    security_amount = models.IntegerField(default=0)
    discount_amount = models.IntegerField(default=0)
    late_fee = models.IntegerField(default=0)
    total_amount = models.IntegerField()

    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_CHOICES,
        default='UPI'
    )

    payment_status = models.CharField(      # 🔥 ADD THIS
        max_length=10,
        choices=PAYMENT_STATUS_CHOICES,
        default='Pending'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Booked'
    )

    order_date = models.DateTimeField(auto_now_add=True)
class Booking(models.Model):

    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)

    STATUS_CHOICES = [
        ('Booked', 'Booked'),
        ('On the Way', 'On the Way'),
        ('Delivered', 'Delivered'),
        ('Returned', 'Returned'),
        ('Cancelled', 'Cancelled'),
    ]

    user_details = models.ForeignKey(user_register, on_delete=models.CASCADE)
    dress_details = models.ForeignKey(Dress, on_delete=models.CASCADE)

    size = models.CharField(max_length=5)
    chest = models.IntegerField()
    waist = models.IntegerField()
    hip = models.IntegerField()

    start_date = models.DateField()
    end_date = models.DateField()
    total_days = models.IntegerField()
    total_price = models.IntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Booked'
    )

    booking_date = models.DateTimeField(auto_now_add=True)



class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    dress_details = models.ForeignKey(Dress, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.IntegerField()

class ReturnItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    condition_choices = [
        ('Good', 'Good'),
        ('Damaged', 'Damaged'),
        ('Lost', 'Lost'),
    ]
    condition = models.CharField(max_length=20, choices=condition_choices, default='Good')
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    returned_date = models.DateField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    fine_paid = models.BooleanField(default=False)


