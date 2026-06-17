from django.urls import path
from accounts.views import login_view, logout_view, jwt_login_api

urlpatterns = [
    path('', login_view, name='login'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    path('api/login/', jwt_login_api, name='jwt_login_api'),
]