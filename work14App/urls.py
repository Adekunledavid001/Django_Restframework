from django.urls import path
from . import views
from rest_framework_simplejwt.views import(TokenObtainPairView,TokenRefreshView,)


urlpatterns = [
    # path('',views.Healthz.as_view(),name=""),
    path('',views.health_check,name=""),
    path("register/", views.register_page, name="register"),
    path('activate/<uid64>/<token>/', views.activate_account, name="activate"), # activate account
    path("login/", views.login_page, name="login"), # login page
    path("password-reset/", views.password_reset_request, name="password-reset"), # password reset
    path("password-reset/<uid64>/<token>/", views.password_reset_confirm, name="password-reset-confirm"),
]


urlpatterns += [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
urlpatterns += [
    # YOUR PATTERNS
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Optional UI:
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]


# urlpatterns = [
#     path("", views.index, name="index"),              # Homepage
#     path("login/", views.login_page, name="login"),   # Login page
#     path("register/", views.register_page, name="register"),  # Register page
#     path("logout/", views.logout_page, name="logout"),  # Register page
#     path('activate/<uid64>/<token>/', views.activate_account, name="activate")
# ]
