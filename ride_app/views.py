from django.shortcuts import render

from ride_app.models import Vehicle , RideBook
from .serializer import DriverSerializer, PaymentSerializer, VehicleSerializer, RideBookSerializer
from rest_framework import  status
from rest_framework.response import Response
from rest_framework.decorators import api_view


# Create your views here.
@api_view(['POST'])
def add_driver(request):
    serializer = DriverSerializer(data = request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data,status=status.HTTP_201_CREATED)
    return Response(serializer.errors,status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def add_vehicle(request):
    serializer = VehicleSerializer(data =  request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data,status=status.HTTP_201_CREATED)
    return Response(serializer.errors,status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_ride(request):
    serializer = RideBookSerializer(data = request.data)
    if serializer.is_valid():
        ride = serializer.save()
        return Response({"ride_id": ride.id,"fare_amount": ride.fare_amount,"status": ride.status},
            status=status.HTTP_201_CREATED)
    return Response(serializer.errors,status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def confirm_booking(request,ride_id):
    try:
        ride = RideBook.objects.get(id=ride_id)
        print("STATUS:", ride.status)
        print("LENGTH:", len(ride.status))

    except RideBook.DoesNotExist:
        return Response({'error':'Ride booking not found'},status=status.HTTP_404_NOT_FOUND)
    
    if ride.status != "Draft":
        return Response({'error':'Only draft rides can be confirmed'},status=status.HTTP_400_BAD_REQUEST)
    
    if ride.driver.status != "Active":
        return Response({"error": "Driver inactive"}, status=status.HTTP_400_BAD_REQUEST)

    if ride.vehicle.status != "Available":
        return Response({"error": "Vehicle not available"},status=status.HTTP_400_BAD_REQUEST)
    
    ride.status = "Confirmed"
    ride.save()
    
    vehicle = ride.vehicle
    vehicle.status = "In Service"
    vehicle.save()
    return Response({"message":"Ride booking confirmed successfully","ride_id": ride.id,"status": ride.status},
                    status=status.HTTP_200_OK)

@api_view(['POST'])
def complete_ride(request,ride_id):
    try:
        ride = RideBook.objects.get(id=ride_id)
    except RideBook.DoesNotExist:
        return Response(
            {"error": "Ride not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Confirmed ride allow
    if ride.status.strip().lower() != "confirmed":
        return Response({"error": "Only confirmed rides can be completed"},status=status.HTTP_400_BAD_REQUEST)

    # Driver validation
    if ride.driver.status != "Active":
        return Response({"error": "Driver inactive"},status=status.HTTP_400_BAD_REQUEST)

    # Vehicle in service
    vehicle = ride.vehicle

    if vehicle.status != "In Service":
        return Response({"error": "Vehicle not in service"},status=status.HTTP_400_BAD_REQUEST)

    # Complete ride
    ride.status = "Completed"
    ride.save()

    # Release vehicle
    vehicle.status = "Available"
    vehicle.save()

    return Response(
        {
            "message": "Ride completed successfully",
            "ride_id": ride.id,
            "status": ride.status
        },status=status.HTTP_200_OK)

@api_view(['POST'])
def make_payment(request):

    serializer = PaymentSerializer(data=request.data)

    if serializer.is_valid():
        payment = serializer.save(status="Completed")

        # update ride payment status
        ride = payment.ride_booking
        ride.payment = "Paid"
        ride.save()

        return Response(
            {
                "message": "Payment Successful",
                "payment_id": payment.id,
                "ride_id": ride.id
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def ride_details(request, ride_id):
    try:
        ride = RideBook.objects.get(id=ride_id)
    except RideBook.DoesNotExist:
        return Response({"error":"Ride not found"},404)

    serializer = RideBookSerializer(ride)
    return Response(serializer.data)