from django.urls import path
from trip import views

urlpatterns = [
    # スポット単体の処理
    path('<int:pk>/', views.spot_detail, name='spot_detail'),
    path('<int:pk>/edit/', views.spot_edit, name='spot_edit'),
    path('<int:pk>/delete/', views.spot_delete, name='spot_delete'),

    # プランに紐づくスポット操作
    path('plan/<int:plan_id>/add/', views.spot_add, name='spot_add'),
    path('plan/<int:plan_id>/add_ajax/', views.add_spot_ajax, name='add_spot_ajax'),
]
