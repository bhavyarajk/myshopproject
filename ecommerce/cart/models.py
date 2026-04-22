from django.contrib.auth.models import User
from django.db import models

from shop.models import Product


class Cart(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)
    date_added = models.DateTimeField(auto_now_add=True)

    def subtotal(self):
        return self.quantity*self.product.price




    def __str__(self):
        return self.user.username


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.IntegerField(null=True)
    ordered_date = models.DateTimeField(auto_now_add=True)
    order_id = models.CharField(max_length=100,null=True)
    payment_method = models.CharField(max_length=100,null=True)
    address=models.TextField(null=True)
    phone=models.CharField(max_length=15,null=True)
    is_ordered=models.BooleanField(default=False)
    delivery_status=models.CharField(default="Pending",max_length=100,null=True)

# o=Order.objects.filter(user=request.user,is_ordered=True)
#
# for i in o:
#     i.order_id
#     i.amount
#     i.ordered_date
#     for j in i.items.all:
#         j.product.name
#         j.product.img
#         j.quantity



    def __str__(self):
        return str(self.order_id)

class OrderItems(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)

    def __str__(self):
        return self.order.order_id




