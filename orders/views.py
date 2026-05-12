

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderStatusUpdateSerializer
from cart.models import CartItem


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by("-created_at")

class OrderStatusUpdateView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [permissions.IsAdminUser]
    http_method_names = ["patch"]
class CreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart_items = CartItem.objects.filter(user=request.user)

        if not cart_items.exists():
            return Response(
                {"error": "Cart is empty"},
                status=400
            )

        # 1. Алдымен stock жетеді ме тексереміз
        for item in cart_items:
            if item.quantity > item.product.stock:
                return Response(
                    {
                        "error": f"Not enough stock for {item.product.name}",
                        "available_stock": item.product.stock,
                        "requested_quantity": item.quantity
                    },
                    status=400
                )

        total_price = 0

        order = Order.objects.create(
            user=request.user,
            total_price=0
        )

        # 2. OrderItem жасаймыз және stock азайтамыз
        for item in cart_items:
            item_total = item.product.price * item.quantity
            total_price += item_total

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

            product = item.product
            product.stock -= item.quantity
            product.save()

        order.total_price = total_price
        order.save()

        # 3. Order жасалғаннан кейін cart тазаланады
        cart_items.delete()

        serializer = OrderSerializer(order)

        return Response({
            "message": "Order created",
            "order": serializer.data
        }, status=201)