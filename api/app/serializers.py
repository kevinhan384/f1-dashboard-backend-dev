from rest_framework import serializers
from .models import UserSelection

class UserSelectionSerializer(serializers.ModelSerializer):
    # Field to show the username in the API response
    user_name = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = UserSelection
        fields = [
            'id', 
            'user', 
            'user_name', 
            'year', 
            'race', 
            'driver_1', 
            'driver_2', 
            'created_at'
        ]
        # user is often handled in the view, so we make it read_only for the serializer
        read_only_fields = ['user', 'created_at']