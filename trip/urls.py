# trip/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('plans/', views.plan_list, name='plan_list'),
    path('plan/<int:pk>/', views.plan_detail, name='plan_detail'),
    path('plan/<int:pk>/map/', plan_map, name='plan_map')
    path('plan/<int:pk>/delete/', views.plan_delete, name='plan_delete'),
    path('plan/<int:plan_id>/edit/', views.plan_edit, name='plan_edit'),

    path('plan/<int:plan_id>/spot/add/', views.spot_add, name='spot_add'),
    path("spot/<int:pk>/edit/", views.spot_edit, name="spot_edit"),
    path('spot/<int:pk>/delete/', views.spot_delete, name='spot_delete'),  # 必要なら削除機能も
    path('spot/<int:spot_id>/info/', views.spot_info, name='spot_info'),
    path('place/<int:pk>/edit/', views.place_edit, name='place_edit'),
    path('place/<int:pk>/delete/', views.place_delete, name='place_delete'),
    path('plan/<int:plan_id>/place/add/', views.place_add, name='place_add'),
    path("plan/<int:plan_id>/route/", views.route_recommend, name="route_recommend"),
    path("plan/<int:plan_id>/route_time/", views.route_recommend_time, name="route_recommend_time"),
    
]
