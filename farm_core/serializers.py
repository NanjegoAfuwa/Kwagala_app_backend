from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Goat, OperationalTask, LiveAlert, ChatMessage

# User Serializer to nested link identity within tasks smoothly
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class GoatSerializer(serializers.ModelSerializer):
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
            'gender',
            'age',
            'health_status',
            'date_added'
        ]


class OperationalTaskSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='task_title')

    class Meta:
        model = OperationalTask
        fields = ['id', 'title', 'is_done', 'assigned_to', 'created_at', 'description', 'priority']


class LiveAlertSerializer(serializers.ModelSerializer):
    message = serializers.CharField(source='display_message')

    class Meta:
        model = LiveAlert
        fields = ['id', 'message', 'corresponding_task_title', 'is_active', 'created_at', 'severity']


class ChatMessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.ReadOnlyField(source='sender.username')
    is_me = serializers.SerializerMethodField()

    class Meta:
        model = ChatMessage
        fields = ['id', 'sender_username', 'text', 'created_at', 'is_me']

    def get_is_me(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.sender == request.user
        return False

        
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