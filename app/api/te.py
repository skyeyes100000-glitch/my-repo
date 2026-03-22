from itertools import count

from rest_framework import viewsets
from rest_framework.decorators import api_view , action
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import OrderCreateSerializer, OrderSerializer, ProductInfoSerializer

from .models import Order, Product

from django.db.models import Max


@api_view(["GET"])
def order_list(request):
    orders= Order.objects.prefetch_related("items__product")
    serializer= OrderSerializer(orders, many= True)
    return Response(serializer.data)


class ProductInfoApiView(APIView):
    def get(self,request):
        products= Product.objects.all()
        serializer = ProductInfoSerializer({
            'products': products,
            'count': products.count(),
            'max_price': products.aaggregate(max_price= Max('price'))['max_price']
        }
        )

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer



    def get_serializer_class(self):
        if self.action == "create" or "update":
            return OrderCreateSerializer
        return super().get_serializer_class()
    
    def perform_create(self, serializer):
        serializer.save(user= self.request.user)

    def get_queryset(self):
        if not self.request.user.is_staff:
            return super().get_queryset().filter(user= self.request.user)
        return super().get_queryset()
    

    @action(detail= False, method= ['GET'], url_path= 'user_orders')
    def user_orders(self, request):
        orders= self.get_queryset().filter(user=self.request.user)
        serializer= self.get_serializer(orders, many= True)
        return Response(serializer.data)
    

    
