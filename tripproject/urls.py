from django.contrib import admin
from django.urls import path, include
from trip import views
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('admin/', admin.site.urls),

    # トップページ
    path('', views.home, name='home'),

    # 認証
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),

    # プラン一覧
    path('plans/', views.plan_list, name='plan_list'),
    path('plan/<int:pk>/delete/', views.plan_delete, name='plan_delete'),

    # プラン関連
    path('plan/', include('trip.plan_urls')),

    # スポット関連（これだけでOK）
    path('spot/', include('trip.spot_urls')),

    # マップ関連
    path('map/', views.map_view, name='map_view'),

    # ルート
    path("plan/<int:plan_id>/route_time/", views.route_recommend_time, name="route_recommend_time"),
    path('plan/<int:plan_id>/route/', views.route_recommend, name='route_recommend'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

