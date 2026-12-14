

from django.urls import path

from project.views import (
    CategoryListView,
    DishDetailView,
    DishListCreateView,
    ProfileView,
    RegisterView,
    ReservationCancelView,
    ReservationDetailView,
    ReservationListCreateView,
    ReservationStatusView,
    TableListView,
)


urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('categories/', CategoryListView.as_view(), name='category-list-create'),
    path('dishes/', DishListCreateView.as_view(), name='dish-list-create'),
    path('dishes/<int:pk>/', DishDetailView.as_view(), name='dish-detail'),
    path('tables/', TableListView.as_view(), name='table-list'),
    path('reservations/', ReservationListCreateView.as_view(), name='reservation-list-create'),
    path('reservations/<int:pk>/', ReservationDetailView.as_view(), name='reservation-detail'),
    path('reservations/<int:pk>/status/', ReservationStatusView.as_view(), name='reservation-status'),
    path('reservations/<int:pk>/cancel/', ReservationCancelView.as_view(), name='reservation-cancel'),
]