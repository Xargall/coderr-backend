from django.db import transaction
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serialize a pricing tier."""

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]

    def validate_features(self, value):
        """Require a list of strings."""
        is_list = isinstance(value, list)
        if not is_list or not all(isinstance(item, str) for item in value):
            raise serializers.ValidationError("Expected a list of strings.")
        return value


class OfferSerializer(serializers.ModelSerializer):
    """Create an offer with its details."""

    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        """Require each offer type exactly once."""
        types = sorted(item["offer_type"] for item in value)
        if types != sorted(name for name, _ in OfferDetail.OFFER_TYPES):
            raise serializers.ValidationError(
                "An offer needs one basic, standard and premium detail."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        """Create the offer and its details."""
        details = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)
        for detail in details:
            OfferDetail.objects.create(offer=offer, **detail)
        return offer


class OfferDetailLinkSerializer(serializers.ModelSerializer):
    """Represent a detail as id and URL."""

    url = serializers.HyperlinkedIdentityField(view_name="offer-detail")

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]


class OfferDetailPathSerializer(OfferDetailLinkSerializer):
    """Represent a detail as id and relative path."""

    url = serializers.SerializerMethodField()

    def get_url(self, obj):
        """Return the relative URL of the detail."""
        return f"/offerdetails/{obj.id}/"


class OfferReadSerializer(serializers.ModelSerializer):
    """Read an offer with detail links and minimum values."""

    details = OfferDetailLinkSerializer(many=True, read_only=True)
    min_price = serializers.FloatField(read_only=True)
    min_delivery_time = serializers.IntegerField(read_only=True)

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
        ]


class OfferListSerializer(OfferReadSerializer):
    """Offer list entry including creator data."""

    details = OfferDetailPathSerializer(many=True, read_only=True)
    user_details = serializers.SerializerMethodField()

    class Meta(OfferReadSerializer.Meta):
        fields = OfferReadSerializer.Meta.fields + ["user_details"]

    def get_user_details(self, obj):
        """Return name and username of the creator."""
        user = obj.user
        return {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "username": user.username,
        }


class OfferUpdateSerializer(serializers.ModelSerializer):
    """Partially update an offer and its details."""

    details = OfferDetailSerializer(many=True, required=False)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        """Require a unique offer_type for each detail."""
        types = [item.get("offer_type") for item in value]
        if None in types:
            raise serializers.ValidationError(
                "Each detail needs an offer_type."
            )
        if len(types) != len(set(types)):
            raise serializers.ValidationError("Offer types must be unique.")
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        """Update the offer, then each given detail."""
        details = validated_data.pop("details", [])
        instance = super().update(instance, validated_data)
        for data in details:
            self._update_detail(instance, data)
        return instance

    def _update_detail(self, offer, data):
        """Update the detail matching the offer_type."""
        detail = offer.details.filter(offer_type=data["offer_type"]).first()
        if detail is None:
            raise serializers.ValidationError(
                {"details": "Unknown offer_type."}
            )
        for field, value in data.items():
            setattr(detail, field, value)
        detail.save()
