from django.urls import path

from users.apps import UsersConfig
from users import views as users_views


app_name = UsersConfig.name

urlpatterns = [
    path('registration/', users_views.UserCreateAPIView.as_view()),
    path('confirmation-code/', users_views.ConfirmationCodeCreateAPIView.as_view()),
    path('me/', users_views.UserMeView.as_view()),
    path('me/password/', users_views.PasswordMeUpdateAPIView.as_view()),
    path('password-recovery/', users_views.PasswordRecoveryAPIView.as_view()),

    path('login/', users_views.LoginView.as_view(), name='token_obtain_pair'),
    path('refresh-token/', users_views.TokenRefreshView.as_view(), name='token_refresh'),
]
