from django.shortcuts import render
from django.views import View
from shop.models import Product
from django.db.models import Q
class SearchView(View):
   def get(self, request):
            query = request.GET['q']
            print(query)  # keyword to search

            p = Product.objects.filter(Q(name__icontains=query) |
                                    Q(description__icontains=query) |
                                    Q(price__icontains=query) )

            context = {'products': p}
            # filter query
            # model lookups
            # __contains
            # Qobject

            return render(request, 'search.html', context)