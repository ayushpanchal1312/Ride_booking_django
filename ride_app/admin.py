from django.contrib import admin
from .models import Driver, Vehicle, RideBook,Payment
# Register your models here.
admin.site.register(Driver)
admin.site.register(Vehicle)
admin.site.register(RideBook)
admin.site.register(Payment)
