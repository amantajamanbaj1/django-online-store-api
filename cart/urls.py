from django.urls import path

from .views import CartListView, AddToCartView, RemoveFromCartView


urlpatterns = [
    path("cart/", CartListView.as_view(), name="cart-list"),
    path("cart/add/", AddToCartView.as_view(), name="cart-add"),
    path("cart/remove/<int:pk>/", RemoveFromCartView.as_view(), name="cart-remove"),
]