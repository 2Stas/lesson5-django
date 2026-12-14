from django.contrib import admin

from project.models import Category, Dish, Reservation, Table


admin.site.register(Category)
admin.site.register(Dish)
admin.site.register(Table)
admin.site.register(Reservation)
