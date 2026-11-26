from django.shortcuts import render
from django.http import JsonResponse
from api.serializers import ProductSerializers, OrderItemSerializer, OrderSerializer
from api.models import Product, Order, OrderItem
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

@api_view(['GET'])
def product_list(request):
    if request.method == 'GET':
        products = Product.objects.all()
        serilizer = ProductSerializers(products, many = True)

        return Response(serilizer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def product_detail(request, pk):
    if request.method =='GET':
        product = get_object_or_404(Product, id = pk)
        serilizer = ProductSerializers(product)
        return Response(serilizer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def order_list(request):
    if request.method == 'GET':
        order = Order.objects.all()
        serilizer = OrderSerializer(order, many = True)
        return Response(serilizer.data, status=status.HTTP_200_OK)