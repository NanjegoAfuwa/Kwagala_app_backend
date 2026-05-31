from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    GoatViewSet, OperationalTaskViewSet, LiveAlertViewSet,
    BreedingViewSet, HealthRecordViewSet, ExpenseViewSet, SalesViewSet,
    RegisterUserView, LoginUserView, RequestPasswordResetView,
    ConfirmPasswordResetView, ChangePasswordView, ChatMessageViewSet
)

router = DefaultRouter()
router.register(r'goats', GoatViewSet, basename='goat')
router.register(r'tasks', OperationalTaskViewSet, basename='operationaltask')
router.register(r'alerts', LiveAlertViewSet, basename='livealert')
router.register(r'breeding', BreedingViewSet, basename='breeding')
router.register(r'health', HealthRecordViewSet, basename='healthrecord')
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'sales', SalesViewSet, basename='sales')
router.register(r'chat', ChatMessageViewSet, basename='chatmessage')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterUserView.as_view(), name='auth_register'),
    path('login/', LoginUserView.as_view(), name='auth_login'),
    path('password-reset/request/', RequestPasswordResetView.as_view(), name='password_reset_request'),
    path('password-reset/confirm/', ConfirmPasswordResetView.as_view(), name='password_reset_confirm'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
]