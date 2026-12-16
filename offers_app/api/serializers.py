from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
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


class OfferSerializer(serializers.ModelSerializer):
    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        if len(value) != 3:
            raise serializers.ValidationError("An offer needs exactly 3 details.")
        return value

    def create(self, validated_data):
        details = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)
        for detail in details:
            OfferDetail.objects.create(offer=offer, **detail)
        return offer


class OfferDetailLinkSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, obj):
        return f"/offerdetails/{obj.id}/"


class OfferReadSerializer(serializers.ModelSerializer):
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
    user_details = serializers.SerializerMethodField()

    class Meta(OfferReadSerializer.Meta):
        fields = OfferReadSerializer.Meta.fields + ["user_details"]

    def get_user_details(self, obj):
        user = obj.user
        return {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "username": user.username,
        }


class OfferUpdateSerializer(serializers.ModelSerializer):
    details = OfferDetailSerializer(many=True, required=False)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        if any("offer_type" not in item for item in value):
            raise serializers.ValidationError("Each detail needs an offer_type.")
        return value

    def update(self, instance, validated_data):
        details = validated_data.pop("details", [])
        instance = super().update(instance, validated_data)
        for data in details:
            self._update_detail(instance, data)
        return instance

    def _update_detail(self, offer, data):
        detail = offer.details.filter(offer_type=data["offer_type"]).first()
        if detail is None:
            raise serializers.ValidationError({"details": "Unknown offer_type."})
        for field, value in data.items():
            setattr(detail, field, value)
        detail.save()
