from django.db import models
from django.contrib.auth.models import User

CATEGORY_CHOICES=(
    ('ML','Milk'),
    ('CR','Curd'),
    ('CP','Chillypowder'),
    ('pp','Pepperpowder'),
    ('ND','noodles'),
    ('TP','Turmericpowder'),
    

)
STATE_CHOICES=(
    ('KR','kerala'),
    ('Tamilnadu','tamilnadu'),
    ('Karnataka','Karnataka'),
    ('UP', 'Uttar Pradesh'),
    ('MH', 'Maharashtra'),
    ('DL', 'Delhi'),
    ('RJ', 'Rajasthan'),



)

STATUS_CHOICE = (
    ('pending', 'Pending'),
    ('accepted', 'Accepted'),
    ('packed', 'Packed'),
    ('on the way', 'On the way'),
    ('delivered', 'Delivered'),
    ('cancel', 'Cancel'),
)


class Product(models.Model):
    title=models.CharField(max_length=100)
    price=models.FloatField()
    descriptions=models.TextField()
    composition = models.TextField(default='')
    prodapp =  models.TextField(default='')
    category=models.CharField(choices=CATEGORY_CHOICES,max_length=2)
    product_image=models.ImageField(upload_to='product')
    def __str__(self):
        return self.title


class Customer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    locality = models.CharField(max_length=100)
    city = models.CharField(max_length=50)
    mobile = models.IntegerField(default=0)
    state = models.CharField(choices=STATE_CHOICES, max_length=50)
    pincode = models.IntegerField()

    def __str__(self):
        return self.name

class Cart(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField(default=1)
    
    @property
    def total_cost(self):
        return self.quantity * self.product.price
    
class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount=models.FloatField()
    razorpay_order_id=models.CharField(max_length=100,blank=True,null=True)
    razorpay_payment_status=models.CharField(max_length=100,blank=True,null=True)
    razorpay_payment_id=models.CharField(max_length=100,blank=True,null=True)
    paid=models.BooleanField(default=False)


class OrderPlaced(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    customer=models.ForeignKey(Customer,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity=models.PositiveBigIntegerField(default=1)
    ordered_date=models.DateTimeField(auto_now=True)
    status=models.CharField(max_length=50,choices=STATUS_CHOICE,default='pending')
    payment=models.ForeignKey(Payment,on_delete=models.CASCADE,default='')

    @property
    def total_cost(self):
        return self.quantity * self.product.price

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)

    class Meta:
       unique_together = ('user', 'product')