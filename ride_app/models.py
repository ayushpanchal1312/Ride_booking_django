from django.db import models

# Create your models here.
class Driver(models.Model):
    STATUS = [
        ('Active','Active') ,
        ('Inactive','Inactive')
    ]
    driver_name = models.CharField(max_length=100,null=False)
    phone = models.CharField(max_length=15,unique=True)
    email = models.CharField(unique=True)
    license_no = models.CharField(max_length=50,unique=True,null=False)
    license_exp = models.DateField()
    status = models.CharField(max_length=10,choices=STATUS)


class Vehicle(models.Model):
    TYPE = [
        ('Mini','Mini'),
        ('sedan','sedan'),
        ('suv','suv')
    ]

    STATUS = [
        ('Available','Available'),
        ('In Service','In Service'),
        ('Maintenance','Maintenance')
    ]

    Vehicle_number = models.CharField(max_length=20,unique=True)
    Vehicle_type = models.CharField(max_length=50,choices=TYPE)
    model = models.CharField(max_length=100)
    registration_exp = models.DateField()
    driver = models.OneToOneField(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default='Available'
    )

class RideBook(models.Model):
    STATUS = [
        ('Draft','Draft'),
        ('Confirmed','Confirmed'),
        ('Completed','Completed')
    ]
    PAYMENT_STATUS = [
        ('Unpaid','Unpaid'),
        ('Paid','Paid')
    ]
    customer_name = models.CharField(max_length=100,null=False)
    customer_phone = models.CharField(max_length=15,unique=True)
    pickup_location = models.CharField(max_length=200)
    drop_location = models.CharField(max_length=200)
    booking_date = models.DateTimeField(auto_now_add=True)
    driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.SET_NULL,
        null = True
    )
    distance = models.FloatField()
    fare_amount = models.DecimalField(max_digits=10,decimal_places=2)
    status =  models.CharField(max_length=20,choices=STATUS,default="Draft")
    payment = models.CharField(max_length=20,choices=PAYMENT_STATUS,default="Unpaid")


class Payment(models.Model):
    PAYMENTS = [
        ('Cash','Cash'),
        ('Upi','Upi'),
        ('Card','Card')
    ]
    STATUS = [
        ('Pending','Pending'),
        ('Completed','Completed'),
        ('Failed','Failed')
    ]
    ride_booking = models.OneToOneField(
    RideBook,
    on_delete=models.CASCADE,
    related_name="payment_details"
    )
    amount = models.DecimalField(max_digits=10,decimal_places=2)
    Payment_method = models.CharField(max_length=10,choices=PAYMENTS)
    transaction_id = models.CharField(max_length=100,blank=True,null=True)
    payment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,default='Pending',choices=STATUS)
    