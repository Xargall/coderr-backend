from rest_framework import serializers

from orders_app.models import Order


class OrderCreateSerializer(serializers.Serializer):
    """Validate the input for a new order."""

    offer_detail_id = serializers.IntegerField()


class OrderSerializer(serializers.ModelSerializer):
    """Serialize an order, only status is writable."""

    class Meta:
        model = Order
        fields = [
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [name for name in fields if name != "status"]

    def validate(self, attrs):
        """Require the status and reject any other field."""
        if "status" not in self.initial_data:
            raise serializers.ValidationError(
                {"status": "This field is required."}
            )
        if set(self.initial_data) - {"status"}:
            raise serializers.ValidationError("Only status can be updated.")
        return attrs
