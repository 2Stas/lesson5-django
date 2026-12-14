from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from project.models import Category, Dish, Reservation, Table
from project.serializers import (
    CategorySerializer,
    DishSerializer,
    ReservationSerializer,
    ReservationStatusSerializer,
    TableSerializer,
)
from project.userSerializer import ProfileSerializer, RegisterUserSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterUserSerializer


class CategoryListView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class DishListCreateView(generics.ListCreateAPIView):
    queryset = Dish.objects.select_related("category")
    serializer_class = DishSerializer


class DishDetailView(generics.RetrieveAPIView):
    queryset = Dish.objects.select_related("category")
    serializer_class = DishSerializer


class TableListView(generics.ListAPIView):
    queryset = Table.objects.all()
    serializer_class = TableSerializer


class ReservationListCreateView(generics.ListCreateAPIView):
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user).select_related("table")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReservationDetailView(generics.RetrieveAPIView):
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user).select_related("table")


@extend_schema(request=ReservationStatusSerializer, responses=ReservationSerializer)
class ReservationStatusView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        reservation = get_object_or_404(Reservation, pk=pk)
        serializer = ReservationStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]

        conflict = (
            new_status in Reservation.ACTIVE_STATUSES
            and Reservation.objects.filter(
                table=reservation.table,
                reservation_date=reservation.reservation_date,
                reservation_time=reservation.reservation_time,
                status__in=Reservation.ACTIVE_STATUSES
            ).exclude(pk=reservation.pk).exists()
        )
        if conflict:
            raise ValidationError(
                {"status": "This table is already reserved for that date and time."}
            )

        reservation.status = new_status
        reservation.save(update_fields=["status"])
        return Response(ReservationSerializer(reservation).data)


@extend_schema(request=None, responses=ReservationSerializer)
class ReservationCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        reservation = get_object_or_404( Reservation, pk=pk, user=request.user)
        if reservation.status == Reservation.Status.COMPLETED:
            raise ValidationError(
                {"status": "A completed reservation cannot be cancelled."}
            )

        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=["status"])
        return Response(ReservationSerializer(reservation).data)


@extend_schema(responses=ProfileSerializer)
class ProfileView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get(self, request):
        return Response(
            {
                "message": f"Hello, {request.user.username}! This is your profile information.",
                "username": request.user.username,
                "userid": request.user.id,
            }
        )
