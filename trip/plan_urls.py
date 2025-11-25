from django.urls import path
from trip import views

urlpatterns = [
    path('<int:pk>/', views.plan_detail, name='plan_detail'),
    path('<int:pk>/edit/', views.plan_edit, name='plan_edit'),
    path('create/', views.plan_create, name='plan_create'),
    path('<int:pk>/map/', views.plan_map, name='plan_map'),
]
