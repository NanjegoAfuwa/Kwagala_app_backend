from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token # <-- DRF Native Login View
from .views import (
    GoatViewSet, OperationalTaskViewSet, LiveAlertViewSet,
    BreedingViewSet, HealthRecordViewSet, ExpenseViewSet, SalesViewSet,
    RegisterUserView
)

router = DefaultRouter()
router.register(r'goats', GoatViewSet, basename='goat')
router.register(r'tasks', OperationalTaskViewSet, basename='operationaltask')
router.register(r'alerts', LiveAlertViewSet, basename='livealert')
router.register(r'breeding', BreedingViewSet, basename='breeding')
router.register(r'health', HealthRecordViewSet, basename='healthrecord')
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'sales', SalesViewSet, basename='sales')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterUserView.as_view(), name='auth_register'),
    path('login/', obtain_auth_token, name='auth_login'), # This outputs a token when sent a user/pass POST
]