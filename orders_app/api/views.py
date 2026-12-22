from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import User
from offers_app.models import OfferDetail
from orders_app.models import Order
from .permissions import IsCustomerOnCreate, IsOrderBusinessUser
from .serializers import OrderCreateSerializer, OrderSerializer


class OrderListCreateView(generics.ListCreateAPIView):
    """List own orders or create a new one."""

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerOnCreate]
    pagination_class = None

    def get_queryset(self):
        """Return orders where the user is customer or business."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def create(self, request, *args, **kwargs):
        """Create an order from an offer detail."""
        data = OrderCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        queryset = OfferDetail.objects.select_related("offer")
        pk = data.validated_data["offer_detail_id"]
        detail = get_object_or_404(queryset, pk=pk)
        order = Order.from_detail(detail, request.user)
        body = OrderSerializer(order).data
        return Response(body, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.UpdateAPIView):
    """Update the status of an order."""

    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsOrderBusinessUser]
    http_method_names = ["patch", "options"]


class OrderCountView(APIView):
    """Count the in-progress orders of a business user."""

    permission_classes = [IsAuthenticated]
    order_status = "in_progress"
    key = "order_count"

    def get(self, request, business_user_id):
        """Return the order count for the configured status."""
        business = get_object_or_404(
            User, pk=business_user_id, type="business"
        )
        count = Order.objects.filter(
            business_user=business, status=self.order_status
        ).count()
        return Response({self.key: count})


class CompletedOrderCountView(OrderCountView):
    """Count the completed orders of a business user."""

    order_status = "completed"
    key = "completed_order_count"
