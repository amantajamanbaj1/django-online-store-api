from rest_framework import generics, permissions
from rest_framework.response import Response

from .models import CartItem
from .serializers import CartItemSerializer, AddCartItemSerializer


class CartListView(generics.ListAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user)
class AddToCartView(generics.CreateAPIView):
    serializer_class = AddCartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        product = request.data.get("product")
        quantity = int(request.data.get("quantity", 1))

        if not product:
            return Response(
                {"error": "Product is required"},
                status=400
            )

        existing_item = CartItem.objects.filter(
            user=request.user,
            product_id=product
        ).first()

        if existing_item:
            existing_item.quantity += quantity
            existing_item.save()

            serializer = CartItemSerializer(existing_item)

            return Response({
                "message": "Cart item quantity updated",
                "cart_item": serializer.data
            }, status=200)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)

        return Response({
            "message": "Product added to cart",
            "cart_item": serializer.data
        }, status=201)


class RemoveFromCartView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        self.destroy(request, *args, **kwargs)
        return Response({"message": "Item removed from cart"})