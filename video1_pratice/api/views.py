from django.shortcuts import render
from django.db.models import Max
from django.http import JsonResponse
from .serializers import (ProductSerializers, 
                          OrderItemSerializer, 
                          OrderSerializer, 
                          ProductInfoSerializer, 
                          OrderCreateSerializer,
                          UserSerializer)
from api.models import Product, Order, OrderItem, User
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated , IsAdminUser , AllowAny
from rest_framework.views import APIView
from .filters import ProductFilter, IsStockFilterBackend, OrderFilter
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from rest_framework import viewsets
from rest_framework.decorators import action
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers
from rest_framework.throttling import ScopedRateThrottle
from .tasks import send_order_confirmation_email

# @api_view(['GET'])  
# def product_list(request):
#     if request.method == 'GET':
#         products = Product.objects.all()
#         serilizer = ProductSerializers(products, many = True)
#         return Response(serilizer.data, status=status.HTTP_200_OK)


class ProductListCreateApiView(generics.ListCreateAPIView):
    throttle_scope = 'products'
    throttle_classes = [ScopedRateThrottle, ]
    
    queryset = Product.objects.all().order_by('pk')
    serializer_class = ProductSerializers
    filterset_class = ProductFilter
    filter_backends = [

        DjangoFilterBackend, 
        filters.SearchFilter,
        filters.OrderingFilter,
        IsStockFilterBackend,

        ]

    pagination_class = None 
    # pagination_class = PageNumberPagination
    # pagination_class.page_size = 3
    # pagination_class.page_query_param = 'pag_num'
    # pagination_class.page_size_query_param = 'size'
    # pagination_class.max_page_size=10

    search_fields = ['=name','description']
    ordering_fields =['name','price', 'stock']


    @method_decorator(cache_page(60 * 60 , key_prefix='product_list'))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def get_queryset(self):
        # import time 
        # time.sleep(2)
        return super().get_queryset()
    
    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method == 'POST':
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()

# @api_view(['GET'])
# def product_detail(request, pk):
#     if request.method =='GET':
#         product = get_object_or_404(Product, id = pk)
#         serilizer = ProductSerializers(product)
#         return Response(serilizer.data, status=status.HTTP_200_OK)

class ProductDetailApiView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializers

    def get_permissions(self):
        self.permission_classes = [AllowAny]
        if self.request.method in ["PATCH","DELETE","PUT"]:
            self.permission_classes = [IsAdminUser]
        print("User:", self.request.user)
        print("Authenticated:", self.request.user.is_authenticated)
        print("Admin:", self.request.user.is_staff)
        print("Authentication method:",
            self.request.successful_authenticator)
        return super().get_permissions()
    


# @api_view(['GET'])
# def order_list(request):
#     if request.method == 'GET':
#         order = Order.objects.prefetch_related('items','items__product').all()
#         serilizer = OrderSerializer(order, many = True)
#         return Response(serilizer.data, status=status.HTTP_200_OK)




class OrderViewset(viewsets.ModelViewSet):
    throttle_scope = 'orders'
    queryset = Order.objects.prefetch_related('items__product')
    serializer_class = OrderSerializer 
    permission_classes =[IsAuthenticated]
    pagination_class = None
    filterset_class = OrderFilter
    filter_backends =[
        DjangoFilterBackend
    ]


    @method_decorator(cache_page(60 * 60 , key_prefix='orderlist_list'))
    @method_decorator(vary_on_headers("Authorization"))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        order = serializer.save(user = self.request.user)
        send_order_confirmation_email.delay(order.order_id, self.request.user.email)
        
    def get_serializer_class(self):
        if self.action == 'create' or self.action == 'update':
            return OrderCreateSerializer
        return super().get_serializer_class()
    
    def get_queryset(self):
        qs =  super().get_queryset()
        if not self.request.user .is_staff:
            qs = qs.filter(user = self.request.user)
        return qs
 
    # #no need
    # @action(
    #         detail=False, 
    #         methods=['Get'], 
    #         url_path='user-orders',
    #         )
    # def user_orders(self, request):
    #     orders = self.get_queryset().filter(user = request.user)
    #     serializer = self.get_serializer(orders, many = True)
    #     return Response(serializer.data)



# class OrderListApiView(generics.ListAPIView):
#     queryset = Order.objects.prefetch_related('items__product')
#     serializer_class = OrderSerializer 

# class UserOrderListApiView(generics.ListAPIView):
#     queryset = Order.objects.prefetch_related('items__product')
#     serializer_class = OrderSerializer
#     permission_classes =[IsAuthenticated,]

#     def get_queryset(self):
#         user = self.request.user
#         qs = super().get_queryset()
#         return qs.filter(user = user) 


class ProductInfoApiView(APIView):
    def get(self, request):
        products = Product.objects.all()
        serializer = ProductInfoSerializer({
            'products':products,
            'count':len(products),
            'max_price':products.aggregate(max_price= Max('price'))['max_price']
        })
        return Response(serializer.data)



class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = None