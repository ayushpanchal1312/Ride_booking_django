from rest_framework import serializers
from .models import Driver, Payment, Vehicle , RideBook
import re
from datetime import date

class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ['driver_name','phone','email','license_no','license_exp']

    def validate_license_number(self,value):
        pattern = r'^[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]{7}$'

        if not re.match(pattern,value):
            raise serializers.ValidationError("invalid Licence Formate")
        
        return value

    def validate_phone(self,value):

        if not value.isdigit():
            raise serializers.ValidationError("Phone must contian digit only")   
        
        if len(value) != 10:
            raise serializers.ValidationError("Phone no must be 10 digit")
        
        return value
    
    def validate_license_exp(self,value):
        if value <= date.today():
            raise serializers.ValidationError("License expiry must be future date")
        return value


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = '__all__'

    def validate_registration_exp(self,value):
        if value <= date.today():
            raise serializers.ValidationError("Registration expiry must be future date")
        return value
    
    def validate_driver(self, driver):

        if Vehicle.objects.filter(
        driver=driver,
        status="Available"
        ).exists():
            raise serializers.ValidationError("Driver already assigned to another vehicle")
        return driver

class RideBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = RideBook
        fields = '__all__'
        read_only_fields = ['fare_amount','status','payment']

    # distance grater than zero
    def validate_distance(self,value):
        if value <= 0:
            raise serializers.ValidationError("Distance must be greater than zero")
        return value
    
    # vehicale and driver status
    def validate(self, data):

        driver = data['driver']
        vehicle = data['vehicle']

        if driver.status != "Active":
            raise serializers.ValidationError({"driver": "Driver inactive"})

        if vehicle.status != "Available":
            raise serializers.ValidationError({"Vehicle": "Vehicle under maintenance"}
        )
        return data
    
    # calculate fare
    def create(self,validated_data):

        distance = validated_data.get('distance')
        per_km = 10

        validated_data["fare_amount"] = (distance * per_km)
        return super().create(validated_data)
    
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['status','payment_date']

    
    def validate(self, data):

        ride = data.get("ride_booking")
        amount = data.get("amount")

        # completed check
        if ride.status != "Completed":
            raise serializers.ValidationError(
                {"ride_booking": "Payment allowed only after ride completion"}
            )

        # Fare match check
        if amount != ride.fare_amount:
            raise serializers.ValidationError( {"amount": "Payment must match ride fare"})

        # One payment rule
        if Payment.objects.filter(
                ride_booking=ride,
                status="Completed"
        ).exists():
            raise serializers.ValidationError({"payment": "Payment already completed"})
        return data
        
    
    

