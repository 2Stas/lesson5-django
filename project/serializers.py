from datetime import datetime

from django.utils import timezone
from rest_framework import serializers

from project.models import Category, Dish, Reservation, Table


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]
        read_only_fields = ["id"]


class DishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = ["id", "name", "description", "price", "category", "available"]
        read_only_fields = ["id"]


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ["id", "number", "seats", "available"]
        read_only_fields = fields


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ["id","user", "table", "reservation_date", "reservation_time", "guests", "status"]
        read_only_fields = ["id", "user", "status"]

    def validate(self, request):
        table = request["table"]
        reservation_date = request["reservation_date"]
        reservation_time = request["reservation_time"]
        guests = request["guests"]

        if not table.available:
            raise serializers.ValidationError(
                {"table": "This table is marked unavailable."}
            )
        if guests > table.seats:
            raise serializers.ValidationError(
                {"guests": "The number of guests is bigger than the table capacity."}
            )

        reservation_datetime = timezone.make_aware(
            datetime.combine(reservation_date, reservation_time),
            timezone.get_current_timezone(),
        )
        if reservation_datetime <= timezone.now():
            raise serializers.ValidationError(
                {"reservation_date": "You can't reservre a table in the past."}
            )

        has_conflict = Reservation.objects.filter(table=table, reservation_date=reservation_date, reservation_time=reservation_time, status__in=Reservation.ACTIVE_STATUSES).exists()
        if has_conflict:
            raise serializers.ValidationError(
                {"table": "This table is already reserved for that date and time."}
            )

        return request


class ReservationStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[(Reservation.Status.PENDING, "Pending"),(Reservation.Status.CONFIRMED, "Confirmed"),
            (Reservation.Status.COMPLETED, "Completed")])
