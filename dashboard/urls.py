from django.urls import path
from dashboard.views import *

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('settings/', company_settings, name='company_settings'),
        path('switch-branch/', switch_branch, name='switch_branch'),


]