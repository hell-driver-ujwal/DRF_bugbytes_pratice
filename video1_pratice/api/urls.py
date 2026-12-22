from django.urls import path
from . import views
from rest_framework import routers
urlpatterns = [
    path('products/', views.ProductListCreateApiView.as_view()),
    
    path('products/info', views.ProductInfoApiView.as_view()), 
    path('products/<int:pk>/', views.ProductDetailApiView.as_view(), name = 'product_detail'),
    path('users/', views.UserListView.as_view()),

    # path('orders/', views.OrderListApiView.as_view()),
    # path('user-orders/', views.UserOrderListApiView.as_view(), name = 'user-orders'),
] 

router = routers.DefaultRouter()
router.register('orders', views.OrderViewset)

urlpatterns += router.urls

 