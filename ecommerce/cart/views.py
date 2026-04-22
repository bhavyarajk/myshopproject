from django.shortcuts import render,redirect

# Create your views here.
import razorpay
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from shop.models import Product
from cart.models import Cart

from cart.forms import OrderForm


class AddToCart(View):
    def get(self,request,i):

        u=request.user #logged in user
        p=Product.objects.get(id=i) #product selected by user

        try:
            c=Cart.objects.get(user=u,product=p) #checks whether the specified product
                                                 #already added by user
            c.quantity+=1  #if yes,increments its quantity by 1
            c.save()
        except: #else creates a new cart record with quantity 1
            c=Cart.objects.create(user=u,product=p,quantity=1)
            c.save()

        return redirect('cart:cartview')


class CartView(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        #total
        total=0
        for i in c:
            total=total+(i.quantity*i.product.price)

        context={'cart':c,'total':total}
        return render(request,'cart.html',context)

class CartDecrement(View):
    def get(self,request,i):
        try:
            print(i)
            c=Cart.objects.get(id=i)
            print(c)
            if c.quantity>1:
                c.quantity-=1
                c.save()
            else:
                c.delete()

        except:
            pass
        return redirect('cart:cartview')

class CartRemove(View):
    def get(self,request,i):
        try:
            print(i)
            c=Cart.objects.get(id=i)
            print(c)
            c.delete()

        except:
            pass
        return redirect('cart:cartview')
import uuid
class Checkout(View):
    def post(self,request):
       form_instance=OrderForm(request.POST)
       if form_instance.is_valid():
           u=form_instance.save(commit=False)

           #user
           user=request.user
           u.user=user

           #totalamount
           c=Cart.objects.filter(user=user)
           total=0
           for i in c:
               total=total+(i.quantity*i.product.price)

           u.amount=total
           u.save()
           if(u.payment_method=="ONLINE"):
               #creates a razorpay Client connection using keys
               client=razorpay.Client(auth=('rzp_test_SeUjdFKe4H1TxH','2DgTi5A7NiyUKVsyNY15cWvg'))

               #creates a new order in razorpay
               response_payment=client.order.create({'amount':int(u.amount*100),'currency':'INR'})

               print(response_payment)
               #Retrieve the order id from response payment
               id=response_payment['id']
               #adds to the order record stored in our db table
               u.order_id=id
               u.save()
               context={'payment':response_payment}
               return render(request, 'payment.html', context)
           else:#COD
               id=uuid.uuid4().hex[:14]
               i='order_COD'+id  #order_COD34567
               u.order_id=i
               u.is_ordered=True
               u.save()

               #cart
               c = Cart.objects.filter(user=user)
               for i in c:
                   item=OrderItems.objects.create(order=u,product=i.product,quantity=i.quantity)
                   item.save()
               c.delete()
               return render(request, 'payment.html')











    def get(self,request):
        form_instance=OrderForm()
        context={'form':form_instance}

        return render(request,'checkout.html',context)

from cart.models import Order,OrderItems
from django.contrib.auth import login
@method_decorator(csrf_exempt,name='dispatch')
class Paymentsuccess(View):

    def post(self,request):

        response=request.POST
        print(response)


        #After successful payment mark the order as True
        id=response['razorpay_order_id']
        o=Order.objects.get(order_id=id)

        o.is_ordered=True
        o.save()


        #Fetch the cart items selected by user
        c=Cart.objects.filter(user=o.user)
        for i in c:
            #adds each item from cart to orderitems
            items=OrderItems.objects.create(order=o,product=i.product,quantity=i.quantity)
            items.save()


        #deletes the cart
        c.delete()



        return render(request,'paymentsuccess.html')



class OrderSummary(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request,'summary.html',context)