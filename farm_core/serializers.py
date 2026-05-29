from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Goat, OperationalTask, LiveAlert

# User Serializer to nested link identity within tasks smoothly
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class GoatSerializer(serializers.ModelSerializer):
    # This automatically includes our custom dynamic python property calculation inside the API payload!
    gestation_days_remaining = serializers.ReadOnlyField()

    class Meta:
        model = Goat
        fields = [
            'id', 
            'tag_id', 
            'name', 
            'breed', 
            'weight', 
            'is_pregnant', 
            'breeding_date', 
            'gestation_days_remaining', 
            'date_added'
        ]


class OperationalTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationalTask
        fields = ['id', 'task_title', 'is_done', 'assigned_to', 'created_at']


class LiveAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = LiveAlert
        fields = ['id', 'display_message', 'corresponding_task_title', 'is_active', 'created_at']
        
from .models import Goat, OperationalTask, LiveAlert, Breeding, HealthRecord, Expense, Sales

# ... keep your existing serializers here ...

class BreedingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Breeding
        fields = ['id', 'mother', 'father_tag_id', 'breeding_date', 'expected_birth', 'kids_born']


class HealthRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthRecord
        fields = ['id', 'goat', 'treatment', 'date_administered', 'notes']


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ['id', 'title', 'amount', 'date', 'category']


class SalesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sales
        fields = ['id', 'goat', 'buyer_name', 'amount_received', 'payment_method', 'date_sold', 'notes']        