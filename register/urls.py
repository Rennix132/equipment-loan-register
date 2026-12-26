from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from loans import views

urlpatterns = [
    path('', views.inventory, name='inventory'),
    path('equipment/<int:asset_id>/', views.equipment, name='equipment'),
    path('equipment/<int:asset_id>/checkout/', views.checkout, name='checkout'),
    path('loans/<int:loan_id>/return/', views.checkin, name='checkin'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('admin/', admin.site.urls),
]
