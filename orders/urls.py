from django.urls import path

from .views import OrderListView, CreateOrderView, OrderStatusUpdateView


urlpatterns = [
    path("orders/", OrderListView.as_view(), name="order-list"),
    path("orders/create/", CreateOrderView.as_view(), name="order-create"),
    path("orders/<int:pk>/status/", OrderStatusUpdateView.as_view(), name="order-status-update"),
]