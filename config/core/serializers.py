from rest_framework import serializers
from .models import (
    User,
    Driver,
    Route,
    RouteStop,
    Message,
    Occurrence,
    DriverLocation
)

# =========================
# USER
# =========================
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'password',
            'first_name',
            'last_name',
            'email',
            'user_type',
            'phone'
        ]

    def create(self, validated_data):
        password = validated_data.pop('password', None)

        user = User(**validated_data)

        if password:
            user.set_password(password)

        user.save()
        return user


# =========================
# DRIVER
# =========================
class DriverSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = Driver
        fields = [
            'id',
            'user',
            'cnh',
            'vehicle_info'
        ]

    def create(self, validated_data):
        user_data = validated_data.pop('user')

        password = user_data.pop('password', None)

        user = User(**user_data)

        if password:
            user.set_password(password)

        user.save()

        driver = Driver.objects.create(user=user, **validated_data)
        return driver


# =========================
# ROUTE STOP
# =========================
class RouteStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteStop
        fields = [
            'id',
            'name',
            'address',
            'order',
            'completed'
        ]


# =========================
# MESSAGE (CHAT)
# =========================
class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = [
            'id',
            'sender',
            'content',
            'is_read',
            'created_at'
        ]


# =========================
# OCCURRENCE
# =========================
class OccurrenceSerializer(serializers.ModelSerializer):
    reported_by = UserSerializer(read_only=True)

    class Meta:
        model = Occurrence
        fields = [
            'id',
            'type',
            'description',
            'reported_by',
            'created_at'
        ]


# =========================
# ROUTE (MAIN)
# =========================
class RouteSerializer(serializers.ModelSerializer):

    # -------- READ --------
    driver = DriverSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    messages = MessageSerializer(many=True, read_only=True)
    occurrences = OccurrenceSerializer(many=True, read_only=True)

    # -------- WRITE --------
    driver_id = serializers.PrimaryKeyRelatedField(
        queryset=Driver.objects.all(),
        source='driver',
        write_only=True
    )

    stops = RouteStopSerializer(many=True, required=False)

    class Meta:
        model = Route
        fields = [
            'id',
            'title',

            # driver
            'driver',
            'driver_id',

            # user
            'created_by',

            # status
            'status',
            'start_time',
            'end_time',

            # nested
            'stops',
            'messages',
            'occurrences',

            # meta
            'created_at',
            'updated_at'
        ]

    # =========================
    # VALIDATIONS
    # =========================
    def validate_stops(self, value):
        orders = [stop['order'] for stop in value]

        if len(orders) != len(set(orders)):
            raise serializers.ValidationError(
                "Ordem das paradas duplicada."
            )

        return value

    def validate(self, data):
        start = data.get('start_time')
        end = data.get('end_time')

        if start and end and end < start:
            raise serializers.ValidationError(
                "End_time não pode ser menor que start_time."
            )

        return data

    # =========================
    # CREATE
    # =========================
    def create(self, validated_data):
        stops_data = validated_data.pop('stops', [])

        route = Route.objects.create(**validated_data)

        RouteStop.objects.bulk_create([
            RouteStop(route=route, **stop)
            for stop in stops_data
        ])

        return route

    # =========================
    # UPDATE
    # =========================
    def update(self, instance, validated_data):
        stops_data = validated_data.pop('stops', None)

        # atualiza campos simples
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        # atualiza stops apenas se enviado
        if stops_data is not None:
            instance.stops.all().delete()

            RouteStop.objects.bulk_create([
                RouteStop(route=instance, **stop)
                for stop in stops_data
            ])

        return instance


# =========================
# DRIVER LOCATION
# =========================
class DriverLocationSerializer(serializers.ModelSerializer):
    driver = DriverSerializer(read_only=True)

    class Meta:
        model = DriverLocation
        fields = [
            'id',
            'driver',
            'latitude',
            'longitude',
            'created_at'
        ]