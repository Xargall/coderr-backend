from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["reviewer", "created_at", "updated_at"]

    def validate_business_user(self, user):
        if user.type != "business":
            raise serializers.ValidationError("Only business users can be reviewed.")
        return user

    def validate(self, attrs):
        reviewer = self.context["request"].user
        if Review.objects.filter(
            reviewer=reviewer, business_user=attrs["business_user"]
        ).exists():
            raise serializers.ValidationError(
                "You have already reviewed this business user."
            )
        return attrs

    def create(self, validated_data):
        return Review.objects.create(
            reviewer=self.context["request"].user, **validated_data
        )


class ReviewUpdateSerializer(ReviewSerializer):
    class Meta(ReviewSerializer.Meta):
        read_only_fields = ["business_user", "reviewer", "created_at", "updated_at"]

    def validate(self, attrs):
        return attrs
