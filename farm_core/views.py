import json
from django.contrib.auth import authenticate # 👈 FIXED: Added authenticate to verify passwords securely
from django.contrib.auth.models import User
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.db.models import Q  
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny

from .models import (
    Goat, OperationalTask, LiveAlert, Breeding, 
    HealthRecord, Expense, Sales, PasswordResetOTP, ChatMessage
)
from .serializers import (
    GoatSerializer, OperationalTaskSerializer, LiveAlertSerializer,
    BreedingSerializer, HealthRecordSerializer, ExpenseSerializer, SalesSerializer,
    ChatMessageSerializer
)

# ==========================================
# 1. CORE FARM MANAGEMENT VIEWSETS
# ==========================================

class GoatViewSet(viewsets.ModelViewSet):
    queryset = Goat.objects.all().order_by('-date_added')
    serializer_class = GoatSerializer


class OperationalTaskViewSet(viewsets.ModelViewSet):
    queryset = OperationalTask.objects.all().order_by('is_done', '-created_at')
    serializer_class = OperationalTaskSerializer


class LiveAlertViewSet(viewsets.ModelViewSet):
    queryset = LiveAlert.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = LiveAlertSerializer


class BreedingViewSet(viewsets.ModelViewSet):
    queryset = Breeding.objects.all().order_by('-breeding_date')
    serializer_class = BreedingSerializer


class HealthRecordViewSet(viewsets.ModelViewSet):
    queryset = HealthRecord.objects.all().order_by('-date_administered')
    serializer_class = HealthRecordSerializer


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.all().order_by('-date')
    serializer_class = ExpenseSerializer


class SalesViewSet(viewsets.ModelViewSet):
    queryset = Sales.objects.all().order_by('-date_sold')
    serializer_class = SalesSerializer


# ==========================================
# 2. AUTHENTICATION & USER MANAGEMENT VIEWS
# ==========================================

class RegisterUserView(APIView):
    # This endpoint must be public so new users can sign up
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not username or not password or not email:
            return Response(
                {"error": "Please provide username, email, and password"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already taken"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create user account safely with encrypted password storage
        user = User.objects.create_user(username=username, email=email, password=password)
        
        # Issue their login verification token immediately on registration success
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "token": token.key,
            "user_id": user.pk,
            "username": user.username
        }, status=status.HTTP_201_CREATED)

class LoginUserView(APIView): # 👈 FIXED: Added your missing smart authentication engine
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        # Cleans input string variables from the Flutter interface
        username_or_email = request.data.get('username', '').strip()
        password = request.data.get('password', '')

        print("\n" + "="*50)
        print("[DEBUG LOG] LOGIN ATTEMPT INCOMING")
        print(f"[DEBUG LOG] Received input credential string: '{username_or_email}'")
        print("="*50)

        if not username_or_email or not password:
            return Response({"error": "Please enter both credentials"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Smart Lookup: Find the user whether they typed an exact username OR an email layout string
            user_record = User.objects.get(Q(username__iexact=username_or_email) | Q(email__iexact=username_or_email))
            
            # Authenticate using Django's security hash manager on the verified username
            user = authenticate(username=user_record.username, password=password)

            if user is not None:
                token, created = Token.objects.get_or_create(user=user)
                print(f"[DEBUG LOG] SUCCESS: {user.username} authenticated successfully.")
                return Response({
                    "token": token.key,
                    "user_id": user.pk,
                    "username": user.username,
                    "email": user.email
                }, status=status.HTTP_200_OK)
            else:
                print("[DEBUG LOG] FAILURE: Password mismatch found.")
                return Response({"error": "Invalid username or password credentials"}, status=status.HTTP_400_BAD_REQUEST)

        except User.DoesNotExist:
            print("[DEBUG LOG] FAILURE: No matching registry found for that user string.")
            return Response({"error": "Invalid username or password credentials"}, status=status.HTTP_400_BAD_REQUEST)


class RequestPasswordResetView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        if not email:
            return Response({"error": "Please provide a valid email address"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(Q(email__iexact=email) | Q(username__iexact=email))
            otp = PasswordResetOTP.generate_for_user(user)
            
            subject = f"🔑 {otp.otp_code} is your Kwagala Farm Security Reset PIN"
            
            message_body = (
                f"Hello {user.username or 'Farmer'},\n\n"
                f"A secure request was initiated to reset your account password on the Kwagala Farm platform.\n\n"
                f"YOUR 4-DIGIT VERIFICATION PIN IS:\n"
                f"=========================\n"
                f"      {otp.otp_code}\n"
                f"=========================\n\n"
                f"This temporary security PIN is strictly bound to your profile and will automatically expire in 15 minutes.\n"
                f"If you did not initiate this action, please ignore this communication safely.\n\n"
                f"Best regards,\n"
                f"Kwagala Farm Automated Security Node"
            )
            
            print("\n" + "="*50)
            print(f"KWAGALA FARM SECURITY PIN FOR {user.email}: [{otp.otp_code}]")
            print("="*50 + "\n")
            
            send_mail(
                subject=subject,
                message=message_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            
            return Response({
                "success": True, 
                "message": "A secure verification PIN has been dispatched directly to your inbox."
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response({
                "success": True, 
                "message": "A secure verification PIN has been dispatched directly to your inbox."
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                "success": False, 
                "error": "The cloud mail delivery network encountered a temporary blockage."
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ConfirmPasswordResetView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        otp_code = request.data.get('otp_code', '').strip()
        new_password = request.data.get('new_password')

        print("\n" + "="*40)
        print("[DEBUG] CONFIRM PASSWORD RESET REQUEST RECEIVED")
        print(f"[DEBUG] Incoming Email Payload: '{email}'")
        print(f"[DEBUG] Incoming PIN Payload: '{otp_code}'")
        print("="*40)

        if not email or not otp_code or not new_password:
            return Response({"error": "All fields are required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(Q(email__iexact=email) | Q(username__iexact=email))
            print(f"[DEBUG] Found matching user: {user.username}")
            
            otp = PasswordResetOTP.objects.filter(user=user, otp_code=otp_code).first()

            if otp:
                print(f"[DEBUG] Database PIN found for this user. Valid status: {otp.is_valid()}")
                if otp.is_valid():
                    user.set_password(new_password)
                    user.save()
                    otp.delete() 
                    print("[DEBUG] SUCCESS: Password successfully rewritten in database!")
                    return Response({"success": True, "message": "Password updated successfully!"}, status=status.HTTP_200_OK)
                else:
                    print("[DEBUG] FAILURE: PIN code has expired.")
                    return Response({"error": "Invalid or expired verification PIN"}, status=status.HTTP_400_BAD_REQUEST)
            else:
                print("[DEBUG] FAILURE: Provided PIN does not match database record for this user.")
                return Response({"error": "Invalid or expired verification PIN"}, status=status.HTTP_400_BAD_REQUEST)
                
        except User.DoesNotExist:
            print("[DEBUG] FAILURE: No user matches the incoming email string.")
            return Response({"error": "Invalid request parameters"}, status=status.HTTP_400_BAD_REQUEST)


from rest_framework.permissions import IsAuthenticated

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not old_password or not new_password:
            return Response({"error": "Both old and new passwords are required"}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.check_password(old_password):
            return Response({"error": "Incorrect current password"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        return Response({"success": True, "message": "Password updated successfully!"}, status=status.HTTP_200_OK)


class ChatMessageViewSet(viewsets.ModelViewSet):
    queryset = ChatMessage.objects.all().order_by('created_at')
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)