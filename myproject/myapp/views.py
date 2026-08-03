from django.shortcuts import render,redirect
from django.contrib import messages

# Create your views here.
from django.http import HttpResponse
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings

from.models import *
def index(request):
    return render(request,'index.html')

def register(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        phonenumber = request.POST['phonenumber']
        username = request.POST['username']
        password = request.POST['password']
        if not phonenumber.isdigit() or len(phonenumber) != 10:
            messages.error(request, "📱 Phone number must be exactly 10 digits.")
            return redirect(register)
        if user_register.objects.filter(username=username).exists():
            return HttpResponse("Username already exists")
        else:
            data=user_register.objects.create(name=name,email=email,phonenumber=phonenumber,username=username,password=password)
            data.save()
            messages.info(request, "🎉 Registration successful! Please login.")
            return redirect(register)

    return render(request,'register.html')

def login(request):
    if request.method =='POST':
        un=request.POST['username']
        pwd=request.POST['password']
        if un == 'admin' and pwd =='1234':
            request.session['adminid'] = un
            return redirect(adminpage)
        try:
            data=user_register.objects.get(username=un)
            if data.password == pwd:
                request.session['userid']=un
                return redirect(userpage)
            else:
                return HttpResponse("password does not match")
        except user_register.DoesNotExist:
            return HttpResponse("Username not found")

    return render(request,'login.html')

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = user_register.objects.get(email=email)
        except:
            messages.info(request,"Email id not registered")
            return redirect(forgot_password)
        # Generate and save a unique token
        token = get_random_string(length=4)
        PasswordReset.objects.create(user=user, token=token)

        # Send email with reset link
        reset_link = f'http://127.0.0.1:8000/reset/{token}'
        try:
            send_mail('Reset Your Password', f'Click the link to reset your password: {reset_link}','settings.EMAIL_HOST_USER', [email],fail_silently=False)
            # return render(request, 'emailsent.html')
        except:
            messages.info(request,"Network connection failed")
            return redirect(forgot_password)

    return render(request, 'frgt.html')

def reset_password(request, token):
    # Verify token and reset the password
    print(token)
    password_reset = PasswordReset.objects.get(token=token)
    # usr = User.objects.get(id=password_reset.user_id)
    if request.method == 'POST':
        new_password = request.POST.get('newpassword')
        repeat_password = request.POST.get('cpassword')
        if repeat_password == new_password:
            password_reset.user.password=new_password
            password_reset.user.save()
            # password_reset.delete()
            return redirect(login)
    return render(request, 'rest-pass.html',{'token':token})

def about(request):
    return render(request,'about.html')

def services(request):
    return render(request,"services.html")

def collections(request):
    return render(request,"collections.html")

def contacts(request):
    return render(request,'contact.html')

from django.db.models import Sum
from django.db.models import Sum

def adminpage(request):
    if not request.user.is_staff:
        return redirect(login)  # only admin can access

    # Get the 5 most recent bookings
    recent_bookings = Booking.objects.order_by('-booking_date')[:5]

    # Total revenue (sum of paid orders)
    total_revenue = Order.objects.filter(payment_status='Paid').aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    # Total orders
    total_orders = Order.objects.count()

    # Total users
    total_users = user_register.objects.count()

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_users': total_users,
        'recent_bookings': recent_bookings,  # ✅ include in context
    }

    return render(request, 'adminpage.html', context)


from .models import Dress, add_size

def add_dresses(request):

    # 🔹 AUTO-CREATE SIZES (runs once safely)
    for s in ['XS', 'S', 'M', 'L', 'XL','XXL']:
        add_size.objects.get_or_create(size=s)

    if request.method == 'POST':
        dressname = request.POST.get('dressname')
        category = request.POST.get('category')
        sizes = request.POST.getlist('size')   # multiple sizes
        color = request.POST.get('color')
        rent_price = request.POST.get('rent_price')
        security_deposit=request.POST.get('security_deposit')
        image = request.FILES.get('image')
        highlights = request.POST.get('highlights')

        if Dress.objects.filter(dressname=dressname).exists():
            messages.error(request, "Product name already exists!")
            return redirect(add_dresses)

            # create dress first
        dress = Dress.objects.create(
            dressname=dressname,
            category=category,
            color=color,
            rent_price=rent_price,
            security_deposit=security_deposit,
            image=image,
            highlights=highlights
        )

        # save many-to-many sizes
        dress.size.set(sizes)

        messages.success(request, "✅ Dress Added Successfully")
        return redirect(add_dresses)


    sizes = add_size.objects.all()
    return render(request, 'add_dresses.html', {'sizes': sizes})


def bride_dresses(request):
    dresses = Dress.objects.filter(category='Bridal').prefetch_related('size')
    return render(request, 'bride_dresses.html', {'dresses': dresses})

def groom_dresses(request):
    dresses = Dress.objects.filter(category='Groom').prefetch_related('size')
    return render(request, 'groom_dresses.html', {'dresses': dresses})




from django.shortcuts import render
from .models import Dress

def dress_search(request):
    query = request.GET.get('q')   # get search value safely

    if query:
        dresses = Dress.objects.filter(dressname__icontains=query)
    else:
        dresses = Dress.objects.all()   # show all if no search

    return render(request, 'bride_dresses.html', {
        'dresses': dresses,
        'query': query
    })

def search_dress(request):
    query = request.GET.get('q')   # get search value safely

    if query:
        dresses = Dress.objects.filter(dressname__icontains=query)
    else:
        dresses = Dress.objects.all()   # show all if no search

    return render(request, 'groom_dresses.html', {
        'dresses': dresses,
        'query': query
    })

def admin_view_bridedress(request):
    dresses = Dress.objects.filter(category='Bridal').prefetch_related('size')
    return render(request, 'admin_view_bridedress.html', {'dresses': dresses})

def admin_view_groomdress(request):
    dresses = Dress.objects.filter(category='Groom').prefetch_related('size')
    return render(request, 'admin_view_groomdress.html', {'dresses': dresses})

def update_dresses(request, id):
    dress = Dress.objects.get(id=id)
    all_sizes = add_size.objects.all()

    if request.method == 'POST':
        dress.dressname = request.POST.get('dressname')
        dress.category = request.POST.get('category')
        dress.color = request.POST.get('color')
        dress.rent_price = request.POST.get('rent_price')
        dress.highlights = request.POST.get('highlights')

        # update image only if uploaded
        if request.FILES.get('image'):
            dress.image = request.FILES.get('image')

        dress.save()

        # update many-to-many sizes
        dress.size.set(request.POST.getlist('size'))

        # redirect based on category
        if dress.category == 'Bridal':
            return redirect(admin_view_bridedress)
        else:
            return redirect(admin_view_groomdress)

    return render(request, 'update_dresses.html', {
        'dress': dress,
        'sizes': all_sizes
    })

def delete_dresses(request,id):
    dress=Dress.objects.get(id=id)
    dress.delete()
    if dress.category == 'Bridal':
        return redirect(admin_view_bridedress)
    else:
        return redirect(admin_view_groomdress)

from django.contrib import messages
from django.shortcuts import redirect
from django.http import HttpResponse


def add_wishlist(request, pid):
    if 'userid' not in request.session:
        messages.error(request, "Please Login First")
        return redirect('login')

    user = user_register.objects.get(username=request.session['userid'])
    dress = Dress.objects.filter(id=pid).first()

    if not dress:
        messages.error(request, "Dress not found")
        return redirect(request.META.get('HTTP_REFERER'))

    obj, created = wishlist.objects.get_or_create(
        user_details=user,
        dress_details=dress
    )

    if created:
        messages.success(request, "Added to wishlist ❤️")
    else:
        messages.info(request, "Already in wishlist")

    return redirect(request.META.get('HTTP_REFERER'))

def view_wishlist(request):
    if 'userid' not in request.session:
        return HttpResponse("Please Login First")

    user = user_register.objects.get(username=request.session['userid'])
    dresses = wishlist.objects.filter(user_details=user)

    return render(request, 'wishlist.html', {'dress': dresses})

def remove_wishlist(request,id):
    wishlist.objects.get(id=id).delete()
    return redirect(view_wishlist)



from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

def add_to_cart(request, id):
    if 'userid' not in request.session:
        messages.error(request, "Please login first")
        return redirect('login')  # your login page URL name

    user = user_register.objects.get(username=request.session['userid'])
    dress = Dress.objects.get(id=id)

    cart_item, created = cart.objects.get_or_create(
        user_details=user,
        dress_details=dress,
        defaults={'quantity': 1}
    )

    cart_url = reverse(view_cart)  # your cart URL pattern name

    if created:
        messages.success(
            request,
            f'Product added to cart successfully ✅ '
        )
    else:
        messages.warning(
            request,
            f'This product is already in your cart ⚠️'
        )

    # Redirect back to the same page
    return redirect(request.META.get('HTTP_REFERER', '/'))




def view_cart(request):
    if 'userid' not in request.session:
        return redirect('login')

    user = user_register.objects.get(username=request.session['userid'])
    items = cart.objects.filter(user_details=user)

    total_rent = sum(item.get_rent_total() for item in items)
    total_security = sum(item.get_security_total() for item in items)

    grand_total = total_rent + total_security

    return render(request, 'view_cart.html', {
        'items': items,
        'total_rent': total_rent,
        'total_security': total_security,
        'grand_total': grand_total
    })





from datetime import datetime, timedelta


LATE_FEE_PER_DAY = 500  # 🔥 Late fee rule

def booking(request, id):
    if 'userid' not in request.session:
        return redirect('login')

    user = user_register.objects.get(username=request.session['userid'])
    dress = Dress.objects.get(id=id)

    if request.method == 'POST':

        start_date = datetime.strptime(
            request.POST.get('start_date'), "%Y-%m-%d"
        ).date()

        rent_duration = int(request.POST.get('rent_duration'))
        end_date = start_date + timedelta(days=rent_duration - 1)

        if end_date < start_date:
            messages.error(request, "Invalid date")
            return redirect(booking, id=id)

        if not is_dress_available(dress, start_date, end_date):
            messages.error(request, "Dress not available")
            return redirect(booking, id=id)

        total_days = rent_duration
        rent_amount = total_days * dress.rent_price
        deposit = dress.security_deposit
        total_price = rent_amount + deposit

        request.session['booking_data'] = {
            'dress_id': dress.id,
            'size': request.POST.get('size'),
            'chest': request.POST.get('chest'),
            'waist': request.POST.get('waist'),
            'hip': request.POST.get('hip'),
            'start_date': start_date.strftime("%Y-%m-%d"),   # <-- convert to string
            'end_date': end_date.strftime("%Y-%m-%d"),
            'total_days': total_days,
            'rent_amount': rent_amount,
            'deposit': deposit,
            'total_price': total_price,
            'late_fee_rule': LATE_FEE_PER_DAY
        }

        return redirect(checkout)

    return render(request, 'booking.html', {'dress': dress})

def is_dress_available(dress, start_date, end_date):
    return not Booking.objects.filter(
        dress_details=dress,
        status__in=['Booked', 'On the Way', 'Delivered'],  # only active bookings
        start_date__lte=end_date,
        end_date__gte=start_date
    ).exists()

def check_availability(request, id):
    dress = Dress.objects.get(id=id)
    available = None

    if request.method == 'POST':
        start_date = datetime.strptime(
            request.POST['start_date'], "%Y-%m-%d"
        ).date()
        end_date = datetime.strptime(
            request.POST['end_date'], "%Y-%m-%d"
        ).date()

        if end_date < start_date:
            return HttpResponse("Invalid date selection")

        available = is_dress_available(dress, start_date, end_date)

    return render(request, 'check_availability.html', {
        'dress': dress,
        'available': available
    })





def checkout(request):
    if 'userid' not in request.session:
        return redirect('login')

    booking_data = request.session.get('booking_data')
    if not booking_data:
        return redirect('userpage')

    user = user_register.objects.get(username=request.session['userid'])
    dress = Dress.objects.get(id=booking_data['dress_id'])

    return render(request, 'checkout.html', {
        'dress': dress,
        'booking': booking_data,
        'user': user,
        'late_fee_rule': booking_data['late_fee_rule']
    })




import razorpay
from datetime import datetime

def place_order(request):

    # 🔐 Check login
    if 'userid' not in request.session:
        return redirect('login')


    # 📦 Get booking session data
    booking_data = request.session.get('booking_data')
    if not booking_data:
        return redirect('checkout')

    user = user_register.objects.get(username=request.session['userid'])
    dress = Dress.objects.get(id=booking_data['dress_id'])
    total = booking_data['total_price']
    total_paise = int(total * 100)

    if request.method == "POST":

        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')
        if payment_method == "COD":

            start_date = datetime.strptime(booking_data['start_date'], "%Y-%m-%d").date()
            end_date = datetime.strptime(booking_data['end_date'], "%Y-%m-%d").date()

            order = Order.objects.create(
                user_details=user,
                address=address,
                total_amount=total,
                payment_method="Cash on Delivery",
                payment_status="Pending",
                status="Confirmed"
            )

            booking = Booking.objects.create(
                order=order,
                user_details=user,
                dress_details=dress,
                size=booking_data['size'],
                chest=booking_data['chest'],
                waist=booking_data['waist'],
                hip=booking_data['hip'],
                start_date=booking_data['start_date'],
                end_date = booking_data['end_date'],
                total_days=booking_data['total_days'],
                total_price=booking_data['total_price'],
                status="Booked"
            )

            OrderItem.objects.create(
                order=order,
                dress_details=dress,
                quantity=1,
                price=total
            )

            del request.session['booking_data']

            return render(request, 'order_success.html', {
                'order': order,
                'booking': booking,
                'payment_type': "Cash on Delivery"
            })


        # 💳 ONLINE PAYMENT (RAZORPAY)

        elif payment_method == "ONLINE":

            try:
                client = razorpay.Client(
                    auth=("rzp_test_SROSnyInFv81S4", "WIWYANkTTLg7iGbFgEbwj4BM")
                )

                payment = client.order.create({
                    'amount': total_paise,
                    'currency': 'INR',
                    'payment_capture': '1'
                })

            except Exception as e:
                return HttpResponse(f"Payment Connection Error: {str(e)}")

            request.session['order_data'] = {
                'user': user.username,
                'address': address,
                'total': total,
                'dress_id': dress.id,
                'razorpay_order_id': payment['id']
            }

            return render(request, 'pay_now.html', {
                'payment': payment,
                'total': total,
                'booking': booking_data,
            })


    return redirect(checkout)
def payment_success(request):

    if 'order_data' not in request.session:
        return HttpResponse("Invalid session")

    data = request.session['order_data']
    booking_data = request.session.get('booking_data')

    user = user_register.objects.get(username=data['user'])
    dress = Dress.objects.get(id=data['dress_id'])

    start_date = datetime.strptime(
        booking_data['start_date'], "%Y-%m-%d"
    ).date()

    end_date = datetime.strptime(
        booking_data['end_date'], "%Y-%m-%d"
    ).date()

    order = Order.objects.create(
        user_details=user,
        address=data['address'],
        total_amount=data['total'],
        payment_method="Online",
        payment_status="Paid",   # 🔥 Important
        status="Booked"
    )

    booking = Booking.objects.create(
        order=order,
        user_details=user,
        dress_details=dress,
        size=booking_data['size'],
        chest=booking_data['chest'],
        waist=booking_data['waist'],
        hip=booking_data['hip'],
        start_date=start_date,
        end_date=end_date,
        total_days=booking_data['total_days'],
        total_price=booking_data['total_price'],
        status="Booked"
    )

    OrderItem.objects.create(
        order=order,
        dress_details=dress,
        quantity=1,
        price=data['total']
    )

    del request.session['order_data']
    del request.session['booking_data']

    return render(request, 'order_success.html', {'order': order})
def user_booking(request):
    if 'userid' not in request.session:
        return redirect('login')

    try:
        user = user_register.objects.get(username=request.session['userid'])
    except user_register.DoesNotExist:
        return redirect('login')

    bookings = Booking.objects.filter(
        user_details=user
    ).order_by('-booking_date')

    return render(request, 'user_booking.html', {
        'bookings': bookings
    })
def admin_order(request):
    orders = Order.objects.all().order_by('-id')
    return render(request, "admin_order.html", {"orders": orders})

def admin_order_details(request,id):
    order = Order.objects.get(id=id)
    context = {
        'orders': order,
        'STATUS_CHOICES': Order.STATUS_CHOICES,
        'PAYMENT_STATUS_CHOICES': Order.PAYMENT_STATUS_CHOICES,
    }
    return render(request, "admin_view_orderdetails.html", {"order": order})


def update_payment_status(request, id):
    order = get_object_or_404(Order, id=id)

    if request.method == "POST":
        payment_status = request.POST.get("payment_status")

        if payment_status:   # Prevent NULL save
            order.payment_status = payment_status
            order.save()
            messages.success(request, "Payment status updated successfully")
        else:
            messages.error(request, "Please select payment status")

    return redirect('admin_order_details', id=id)



from django.shortcuts import get_object_or_404
from django.contrib import messages

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

def update_order_status(request, id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=id)
        order.status = request.POST.get("status")
        order.save()
        messages.success(request, "Order status updated successfully")
    return redirect('admin_order_details', id=id)

def remove_viewcart(request,id):
    cart.objects.get(id=id).delete()
    return redirect(view_cart)


def user_details(request):
    data=user_register.objects.all()
    return render(request, "user_details.html", {'data': data})

def userpage(request):
    return render(request,'userpage.html')

def logout(request):
    return render(request,'index.html')


from django.conf import settings


def admin_booking_list(request):
    bookings = Booking.objects.all().order_by('-booking_date')
    return render(request, "admin_booking_list.html", {"bookings": bookings})


# -------------------------------
# APPROVE / REJECT BOOKING
# -------------------------------

def update_booking_status(request, id):
    booking = Booking.objects.get(id=id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        booking.status = new_status
        booking.save()

        if new_status == "Booked":
            send_mail(
                "Booking Confirmed",
                f"Hello {booking.user_details.name},\n\n"
                f"Your booking for {booking.dress_details.dressname} is confirmed.\n"
                f"Start Date: {booking.start_date}\n"
                f"End Date: {booking.end_date}\n\n"
                f"Thank you!",
                settings.EMAIL_HOST_USER,
                [booking.user_details.email],
                fail_silently=False
            )
            messages.success(request, f"Booking status updated confirm successfully!")

    return redirect(admin_booking_list)
def profile(request):
    # Check login session
    if 'userid' not in request.session:
        return redirect('login')

    try:
        user = user_register.objects.get(username=request.session['userid'])
    except user_register.DoesNotExist:
        return redirect(login)

    # Handle Image Upload
    if request.method == 'POST':
        if request.FILES.get('profile_image'):
            user.profile_image = request.FILES['profile_image']
            user.save()
            return redirect(profile)

    return render(request, 'profile.html', {'user': user})


def payment_history(request):

    status = request.GET.get('status')

    orders = Order.objects.all().order_by('-id')

    if status:
        orders = orders.filter(payment_status=status)

    return render(request, "payment_history.html", {
        "orders": orders
    })






def return_requests_list(request):
    if 'adminid' not in request.session:
        return redirect(login)

    returns = ReturnItem.objects.filter(processed=False).order_by('-returned_date')
    return render(request, 'admin_return_request.html', {'returns': returns})



from decimal import Decimal
from datetime import date, datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import ReturnItem

def process_return(request, id):
    if 'adminid' not in request.session:
        return redirect('login')

    return_item = get_object_or_404(
        ReturnItem.objects.select_related(
            'booking', 'booking__user_details', 'booking__dress_details', 'booking__order'
        ),
        id=id
    )

    booking = return_item.booking
    user = booking.user_details
    dress = booking.dress_details

    extra_due = Decimal(0)

    if request.method == 'POST':
        condition = request.POST.get('condition')
        fine = Decimal(request.POST.get('fine') or 0)

        # Returned date
        returned_date = date.today()

        # Late fee calculation
        end_date = booking.end_date
        if isinstance(end_date, datetime):
            end_date = end_date.date()
        late_days = max((returned_date - end_date).days, 0)
        fine += Decimal(late_days * 50)

        # Security deposit logic
        security_amount = Decimal(dress.security_deposit)
        if fine >= security_amount:
            refund = Decimal(0)
            extra_due = fine - security_amount
        else:
            refund = security_amount - fine
            extra_due = Decimal(0)

        # Update ReturnItem
        return_item.condition = condition
        return_item.fine_amount = fine
        return_item.refund_amount = refund
        return_item.processed = True
        return_item.returned_date = returned_date
        return_item.save()

        # Update Booking and Order
        booking.status = 'Returned'
        booking.save()

        if booking.order:
            booking.order.status = 'Returned'
            booking.order.payment_status = 'Refunded'
            booking.order.late_fee = fine
            booking.order.save()

        # Send email to user
        send_mail(
            "Return Processed",
            f"""
Hello {user.name},

Your return for {dress.dressname} has been processed.

Security Deposit Paid: ₹{security_amount}
Total Fine: ₹{fine}

Refund Amount: ₹{refund}
Extra Fine Due: ₹{extra_due}

Thank you!
""",
            settings.EMAIL_HOST_USER,
            [user.email],
            fail_silently=False
        )

        messages.success(request, "Return processed successfully!")
        return redirect('admin_return_list')

    return render(request, 'admin_process_return.html', {
        'return_item': return_item,
        'extra_due': extra_due
    })
def adminview_process_return (request):
    return render(request,"adminview_process_return.html")

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

def request_return(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    # Only Delivered bookings can request return
    if booking.order.status != "Delivered":
        messages.error(request, "Return request not allowed for this booking")
        return redirect(user_booking)

    # ✅ Change BOOKING status (not only order)
    booking.status = "Return Requested"
    booking.save()

    # ✅ Create ReturnItem record (VERY IMPORTANT)
    ReturnItem.objects.create(booking=booking)

    # Optional: also update order status
    booking.order.status = "Return Requested"
    booking.order.save()

    # Send email to admin
    send_mail(
        subject=f"Return Request from {booking.user_details.name}",
        message=f"User {booking.user_details.name} has requested to return dress {booking.dress_details.dressname}.",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[settings.EMAIL_HOST_USER],
        fail_silently=False
    )

    messages.success(request, "Return request sent to admin")
    return redirect(user_booking)

# def mark_fine_paid(request, id):
#     if 'adminid' not in request.session:
#         return redirect('login')
#
#     return_item = get_object_or_404(ReturnItem, id=id)
#     return_item.fine_paid = True
#     return_item.save()
#     messages.success(request, "Fine marked as paid successfully!")
#     return redirect('admin_return_list')



def mark_fine_paid(request, id):
    if 'adminid' not in request.session:
        return redirect('login')

    return_item = get_object_or_404(ReturnItem, id=id)
    if return_item.fine_amount > 0 and not return_item.fine_paid:
        return_item.fine_paid = True
        return_item.save()

        # ✅ Optionally, update user's balance if you track refunds/fines separately
        user = return_item.booking.user_details
        user.balance += return_item.refund_amount  # add refund to user's balance
        user.save()

        messages.success(request, f"Fine of ₹{return_item.fine_amount} marked as paid and refund updated.")
    else:
        messages.info(request, "No fine to pay or already paid.")

    return redirect('admin_return_list')

# admin_views.py



def admin_return_list(request):
    if 'adminid' not in request.session:
        return redirect('login')

    return_items = ReturnItem.objects.filter(processed=True).select_related(
        'booking', 'booking__user_details', 'booking__dress_details', 'booking__order'
    ).order_by('-returned_date')

    return render(request, 'admin_return_list.html', {
        'return_items': return_items
    })

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from decimal import Decimal
from .models import ReturnItem

def mark_refund_paid(request, id):
    # Admin session check
    if 'adminid' not in request.session:
        return redirect('login')

    return_item = get_object_or_404(ReturnItem, id=id, processed=True)

    if return_item.refund_amount <= 0:
        messages.error(request, "Refund amount is zero, cannot mark as paid.")
        return redirect('admin_return_list')

    # Mark fine/refund as paid
    return_item.fine_paid = True
    return_item.save()

    # Send email to user
    user = return_item.booking.user_details
    dress = return_item.booking.dress_details
    refund_amount = return_item.refund_amount

    send_mail(
        "Refund Processed",
        f"""
Hello {user.name},

Your refund for {dress.dressname} has been processed successfully.

Refund Amount: ₹{refund_amount}

Thank you for using our service!
""",
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False
    )

    messages.success(request, f"Refund of ₹{refund_amount} sent to {user.name} successfully!")
    return redirect('admin_return_list')




from django.shortcuts import render, redirect
from django.contrib import messages
from myapp.models import user_register

def edit_profile(request):
    # Check user login
    if 'userid' not in request.session:
        return redirect('login')

    user = user_register.objects.get(username=request.session['userid'])

    if request.method == 'POST':
        # Update profile image
        if 'profile_image' in request.FILES:
            user.profile_image = request.FILES['profile_image']

        # Update other fields
        user.name = request.POST.get('name', user.name)
        user.email = request.POST.get('email', user.email)
        user.phonenumber = request.POST.get('phonenumber', user.phonenumber)

        user.save()
        messages.success(request, "Profile updated successfully!")

        # ✅ Use URL name instead of function
        return redirect(profile)  # redirect to profile page

    return render(request, 'edit_profile.html', {'user': user})


