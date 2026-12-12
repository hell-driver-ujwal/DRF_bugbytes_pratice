from django.contrib import admin
from .models import Product, Order , OrderItem, User
# Register your models here.

class OrderTabularInlines(admin.TabularInline):
    model = OrderItem


class OrderAdmin(admin.ModelAdmin):
    inlines=[
        OrderTabularInlines
    ]

admin.site.register(Product)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
admin.site.register(User)

 