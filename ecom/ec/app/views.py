from django.shortcuts import render,redirect
from django.views import View
import razorpay
from django.db.models import Count
from . forms import CustomerProfileForm, CustomerRegistrationForm
from django.contrib import messages
from .models import Cart, Customer, Product, Payment, OrderPlaced ,Wishlist 
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.db.models import Q
from django.http import JsonResponse
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404


@login_required
def home(request):
    totalitem=0
    wishitem=0
    if request.user.is_authenticated:
        totalitem=len(Cart.objects.filter(user=request.user))
        wishitem=len(Wishlist.objects.filter(user=request.user))
    return render(request,'app/home.html',locals())

@login_required
def about(request):
    totalitem=0
    wishitem=0
    if request.user.is_authenticated:
        totalitem=len(Cart.objects.filter(user=request.user))
        wishitem=len(Wishlist.objects.filter(user=request.user))
    return render(request,'app/about.html',locals())
@login_required
def contact(request):
    totalitem = 0
    wishitem=0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem=len(Wishlist.objects.filter(user=request.user))
    return render(request, 'app/contact.html', locals())

@method_decorator(login_required,name='dispatch')
class CategoryView(View):
    def get(self,request,val):
        totalitem=0
        wishitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
            wishitem=len(Wishlist.objects.filter(user=request.user))
        product=Product.objects.filter(category=val)
        title=Product.objects.filter(category=val).values('title')
        return render (request,'app/category.html',locals())

@method_decorator(login_required,name='dispatch')
class CategoryTitle(View):
    def get(self,request,val):
        totalitem=0
        wishitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
            wishitem=len(Wishlist.objects.filter(user=request.user))
        product=Product.objects.filter(title=val)
        title=Product.objects.filter(category=product[0].category).values('title')
        return render(request,'app/category.html',locals())

@method_decorator(login_required,name='dispatch')
class ProductDetail(View):
    def get(self,request,pk):
        product=Product.objects.get(pk=pk)
        wishlist=Wishlist.objects.filter(Q(product=product)& Q(user=request.user))
        totalitem=0
        wishitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
            wishitem=len(Wishlist.objects.filter(user=request.user))
        return render(request,'app/productDetail.html',locals())


class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        totalitem=0
        wishitem=0
        if request.user.is_authenticated:
           totalitem=len(Cart.objects.filter(user=request.user))
       
        return render(request, 'app/customerregistration.html', locals())
    def post(self,request):
        form=CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'Congratulations! user registrstion successfully')

        else:
            messages.warning(request,'Invalid input data')
        return render(request,'app/customerregistration.html',locals())
@method_decorator(login_required,name='dispatch')    
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        totalitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
            return render(request, 'app/profile.html', locals())
    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            user = request.user
            name = form.cleaned_data['name']
            locality = form.cleaned_data['locality']
            city = form.cleaned_data['city']
            mobile = form.cleaned_data['mobile']
            state = form.cleaned_data['state']
            pincode = form.cleaned_data['pincode']
            reg = Customer(user=user, name=name, locality=locality, city=city,
                           mobile=mobile, state=state, pincode=pincode)
            reg.save()
            messages.success(request, 'Congratulations! Profile saved successfully')
        else:
            messages.warning(request, 'Invalid input data')
        return render(request, 'app/profile.html', locals())
@login_required

def address(request):
    totalitem=0
    if request.user.is_authenticated:
        totalitem=len(Cart.objects.filter(user=request.user))
    add = Customer.objects.filter(user=request.user)
    return render(request,'app/address.html',locals())

class updateAddress(View):
    def get (self,request,pk):
        add= Customer.objects.get(pk=pk)
        form = CustomerProfileForm(instance=add)
        totalitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
        return render (request,'app/updateAddress.html',locals())
    def post (self,request,pk):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            add=Customer.objects.get(pk=pk)
            add.name=form.cleaned_data['name']
            add.locality=form.cleaned_data['locality']
            add.city=form.cleaned_data['city']
            add.mobile=form.cleaned_data['mobile']
            add.state=form.cleaned_data['state']
            add.pincode=form.cleaned_data['pincode']
            add.save()
            messages.success(request,'Congratulation profile update successfully')
        else:
            messages.warning(request,"Invalid Data Input")
        return redirect ('address')
@login_required
def add_to_cart(request):
    
    user = request.user
    product_id = request.GET.get('prod_id')
    product = Product.objects.get(id=product_id)

    existing_item = Cart.objects.filter(user=user, product=product).first()
    if existing_item:
        existing_item.quantity += 1
        existing_item.save()
    else:
        Cart(user=user, product=product).save()
    
    return redirect('/cart')
@login_required
def show_cart(request):
    totalitem=0
    if request.user.is_authenticated:
        totalitem=len(Cart.objects.filter(user=request.user))
    user=request.user
    cart=Cart.objects.filter(user=user)
    amount=0
    for p in cart:
        value =p.quantity*p.product.price
        amount =amount+value
    totalamount=amount+40
    return render(request, 'app/addtocart.html',locals())

def show_wishlist(request):
    user=request.user
    product=Wishlist.objects.filter(user=user)
    return render(request,'app/wishlist.html',locals())

@method_decorator(login_required,name='dispatch')
@method_decorator(login_required,name='dispatch')
class CheckoutView(View):
    def get(self, request):
        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)
        famount = 0
        totalitem=0
        if request.user.is_authenticated:
            totalitem=len(Cart.objects.filter(user=request.user))
        for item in cart_items:
            famount += item.quantity * item.product.price
        total_amount = famount + 40

        razoramount = int(total_amount * 100)

        client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
        data = {'amount': razoramount, 'currency': 'INR', 'payment_capture': 1}
        payment_response = client.order.create(data=data)

        order_id = payment_response['id']
        order_status = payment_response['status']

        if order_status == 'created':
            payment = Payment(
                user=user,
                amount=total_amount,
                razorpay_order_id=order_id,
                razorpay_payment_status=order_status
            )
            payment.save()

        return render(request, 'app/checkout.html', {
            'add': add,
            'cart_items': cart_items,
            'total_amount': total_amount,
            'razorpayamount': razoramount,
            'order_id': order_id,
            'RAZOR_KEY_ID': settings.RAZOR_KEY_ID,  # ✅ FIXED: pass public key
        })

    def post(self, request):
        custid = request.POST.get('custid')
        if not custid:
            messages.error(request, "Please select a shipping address.")
            return redirect('checkout')

        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)

        famount = 0
        for item in cart_items:
            famount += item.quantity * item.product.price
        total_amount = famount + 40

        return render(request, 'app/checkout.html', {
            'add': add,
            'cart_items': cart_items,
            'total_amount': total_amount,
            'cust_id': custid,
            'RAZOR_KEY_ID': settings.RAZOR_KEY_ID,  # ✅ FIXED
        })


    def post(self, request):
        custid = request.POST.get('custid')
        if not custid:
            messages.error(request, "Please select a shipping address.")
            return redirect('checkout')  # Ensure this is the correct URL name in your urls.py

        user = request.user
        add = Customer.objects.filter(user=user)
        cart_items = Cart.objects.filter(user=user)

        famount = 0
        for item in cart_items:
            famount += item.quantity * item.product.price
        total_amount = famount + 40

        return render(request, 'app/checkout.html', {
            'add': add,
            'cart_items': cart_items,
            'total_amount': total_amount,
            'cust_id': custid,  # This is used in the JS redirect
        })
@login_required
def payment_done(request):
    order_id=request.GET.get('order_id')
    payment_id=request.GET.get('payment_id')
    cust_id=request.GET.get('cust_id')
    user=request.user
    customer=Customer.objects.get(id=cust_id)
    payment=Payment.objects.get(razorpay_order_id=order_id)
    payment.paid=True
    payment.razorpay_payment_id=payment_id
    payment.save()
    cart=Cart.objects.filter(user=user)
    for c in cart:
        OrderPlaced(user=user,customer=customer,product=c.product,quantity=c.quantity,payment=payment).save()
        c.delete()
    return redirect('orders')
def orders(request):
    totalitem=0
    if request.user.is_authenticated:
        totalitem=len(Cart.objects.filter(user=request.user))
    order_placed=OrderPlaced.objects.filter(user=request.user)
    return render(request, 'app/orders.html',locals())
@login_required
def plus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        product = Product.objects.get(id=prod_id)        
        cart = Cart.objects.filter(product=product, user=request.user).first()
        
        if cart:
            cart.quantity += 1
            cart.save()

            amount = 0.0
            shipping_amount = 40.0
            cart_items = Cart.objects.filter(user=request.user)
            for item in cart_items:
                amount += item.quantity * item.product.price

            data = {
                'quantity': cart.quantity,
                'amount': amount,
                'totalamount': amount + shipping_amount
            }
            return JsonResponse(data)
@login_required
def minus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        product = Product.objects.get(id=prod_id)

      
        cart = Cart.objects.filter(product=product, user=request.user).first()
        
        if cart:
            cart.quantity -= 1
            cart.save()

            amount = 0.0
            shipping_amount = 40.0
            cart_items = Cart.objects.filter(user=request.user)
            for item in cart_items:
                amount += item.quantity * item.product.price

            data = {
                'quantity': cart.quantity,
                'amount': amount,
                'totalamount': amount + shipping_amount
            }
            return JsonResponse(data)
    

@login_required   
def remove_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        product = Product.objects.get(id=prod_id)
        cart = Cart.objects.filter(product=product, user=request.user).first()

        if cart:
            cart.delete()

        amount = 0.0
        shipping_amount = 40.0
        cart_items = Cart.objects.filter(user=request.user)
        for item in cart_items:
            amount += item.quantity * item.product.price

        data = {
            'amount': amount,
            'totalamount': amount + shipping_amount
        }
        return JsonResponse(data)



def plus_wishlist(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        product = Product.objects.get(id=prod_id)
        user = request.user
        Wishlist.objects.get_or_create(user=user, product=product)
        data = {
            'messages': 'Wishlist Added Successfully',
        }
        return JsonResponse(data)

def minus_wishlist(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        product = Product.objects.get(id=prod_id)
        user = request.user
        try:
            wishlist_item = Wishlist.objects.get(user=user, product=product)
            wishlist_item.delete()
            data = {
                'messages': 'Wishlist removed successfully',
            }
        except Wishlist.DoesNotExist:
            data = {
                'error': 'Wishlist item does not exist',
            }
        return JsonResponse(data)

def search(request):
    query=request.GET['search']
    product=Product.objects.filter(Q(title__icontains=query))
    return render(request,'app/search.html',locals())

def delete_address(request, pk):
    address = get_object_or_404(Customer, pk=pk, user=request.user)
    address.delete()
    return redirect('address')

@login_required
def buy_now(request, pk):
    product = get_object_or_404(Product, pk=pk)
    totalitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
    return render(request, 'app/buynow.html', locals())

@method_decorator(login_required, name='dispatch')
@method_decorator(login_required, name='dispatch')
class CheckoutBuyNowView(View):
    def post(self, request):
        prod_id = request.POST.get('prod_id')
        quantity = int(request.POST.get('quantity', 1))
        product = get_object_or_404(Product, id=prod_id)

        famount = product.price * quantity
        total_amount = famount + 40

        razoramount = int(total_amount * 100)

        client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
        data = {'amount': razoramount, 'currency': 'INR', 'payment_capture': 1}
        payment_response = client.order.create(data=data)

        order_id = payment_response['id']
        order_status = payment_response['status']

        if order_status == 'created':
            payment = Payment(
                user=request.user,
                amount=total_amount,
                razorpay_order_id=order_id,
                razorpay_payment_status=order_status
            )
            payment.save()

        add = Customer.objects.filter(user=request.user)

        return render(request, 'app/checkout.html', {
            'add': add,
            'product': product,
            'quantity': quantity,
            'total_amount': total_amount,
            'razorpayamount': razoramount,
            'order_id': order_id,
            'is_buy_now': True,
            'RAZOR_KEY_ID': settings.RAZOR_KEY_ID,  # ✅ FIXED
        })

