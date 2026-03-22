import time
from django.db.models import Max
from django.http import JsonResponse
from django.shortcuts import get_object_or_404 
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.decorators import api_view , action
from rest_framework.pagination import (LimitOffsetPagination,
                                       PageNumberPagination)
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.filters import INStockFilterBackend, OrderFilter, ProductFilter
from api.models import Order, OrderItem, Product, User
from api.serializers import (OrderSerializer, ProductInfoSerializer,
                             ProductSerializer, OrderCreateSerializer,UserSerializer)

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers

from rest_framework.throttling import ScopedRateThrottle
from api.tasks import send_order_confirmation_email

# @api_view(['GET'])
# def order_list(request):
#     orders = Order.objects.prefetch_related('items__product')
#     serializer = OrderSerializer(orders,many=True )
#     return Response (serializer.data)

class ProductInfoApiView(APIView):      
    
    def get(self , request):
        products = Product.objects.all()
        serializer =ProductInfoSerializer({
            'products': products,
            'count': len(products),
            'max_price': products.aggregate( max_price= Max('price'))['max_price']  #.aggregate() Returns a dictionary with a single final value
        })
        return Response (serializer.data) 

# GENERICS API:
class ProductListCreateApiView(generics.ListCreateAPIView):
    queryset = Product.objects.order_by('pk')
    # queryset = Product.objects.exclude(stock__gt=0)
    # queryset = Product.objects.filter(stock__gt=0)
    serializer_class =  ProductSerializer
    #FilterBackend
    filter_backends = [DjangoFilterBackend,               #field filtering
                       filters.SearchFilter,              #text search
                       filters.OrderingFilter,            #ordering by
                       INStockFilterBackend               #customized filterbackend
                      ]
                                     
    filterset_class = ProductFilter
    search_fields = ['=name', 'description']
    ordering_fields = ['name', 'price', 'stock']
    pagination_class= None
    # throttle_scope= 'products'
    # throttle_classes= [ScopedRateThrottle]


    #pagination customizing
    # pagination_class = LimitOffsetPagination       #infinite scroll and process huge datasets
    # pagination_class = PageNumberPagination
    # pagination_class.page_size_query_param = 'size'     #allow the client customize page size
    # pagination_class.max_page_size = 10
    
    # def get_permissions(self):
    #     self.permission_classes = [AllowAny]
    #     if self.request.method == 'POST':
    #         self.permission_classes = [IsAdminUser]
    #     return super().get_permissions()
    

    # @method_decorator(cache_page(60*15, key_prefix='products-list'))
    # def list(self, request, *args, **kwargs):
    #     return super().list(request, *args, **kwargs)
    
    # def get(self, request, *args, **kwargs):
    #     time.sleep(2)
    #     return super().get(request, *args, **kwargs)
    




# class ProductCreateApiView(generics.CreateAPIView):
#     model = Product
#     serializer_class = ProductSerializer

#     def create(self, request, *args, **kwargs):
#         print(request.POST['price'])
#         return super().create( request, *args, **kwargs)


class ProductDetailApiView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class =  ProductSerializer
    # lookup_url_kwarg = 'product_id'

    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method  in ['PUT' , 'PATCH' , 'DELETE']:     # == 'PUT' or 'PATCH' or 'DELETE'
            self.permission_classes = [IsAdminUser]
            
        return super().get_permissions()


class OrderListApiView(generics.ListAPIView):
    queryset = Order.objects.prefetch_related('items__product')
    serializer_class = OrderSerializer

class UserOrderListApiView(generics.ListAPIView):
    queryset = Order.objects.prefetch_related('items__product')
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return super().get_queryset().filter(user= self.request.user)
   
    # def get_queryset(self):
    #     qs = super().get_queryset()
    #     return qs.filter(user=self.request.user)
   

# VIEWSET:    
class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related('items__product')
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]        #by default in settings
    pagination_class = None
    filter_backends = [DjangoFilterBackend]
    filterset_class = OrderFilter
    throttle_scope= 'orders'
    
    @method_decorator(cache_page(60*15, key_prefix='order-list'))
    @method_decorator(vary_on_headers('Authorization'))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    

    def get_serializer_class(self):
        if self.action == "create" or "update":
             return OrderCreateSerializer
        return super().get_serializer_class()
    
    # def perform_update(self, serializer):
    #     serializer.save(user=self.request.user)

    def perform_create(self, serializer):
        order = serializer.save(user= self.request.user)
        send_order_confirmation_email.delay(order.order_id , self.request.user.email)
        

    def get_queryset(self):
        if  not self.request.user.is_staff:
            return super().get_queryset().filter(user= self.request.user)
        return super().get_queryset()
    
    # so we dont need this anymore: only use it if you want to customize specific Methods to define its action
    # @action(detail=False, methods=['GET'], url_path= 'user-orders')
    # def user_orders(self , request):
    #     orders = self.get_queryset().filter(user= request.user)
    #     serializer = self.get_serializer(orders , many=True)
    #     return Response(serializer.data)
    

class UserListAPIView(generics.ListAPIView):
    queryset= User.objects.all()
    serializer_class = UserSerializer
    


