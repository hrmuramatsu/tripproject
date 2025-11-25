from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from django.db import models
from django.contrib.auth.models import User


created_at = models.DateTimeField(auto_now_add=True, default=timezone.now)

# おすすめ表示
class PlanViewHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plan = models.ForeignKey('Plan', on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} viewed {self.plan}"


# -------------------------
# 旅行計画
# -------------------------
class Plan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
# 公開許可
    is_public = models.BooleanField(default=False)
    image1 = models.ImageField(upload_to="plan_images/", blank=True, null=True)
    image2 = models.ImageField(upload_to="plan_images/", blank=True, null=True)



    def __str__(self):
        return f"{self.title} ({self.user.username})"

# -------------------------
# スポット（地図上の場所）
# -------------------------
# trip/models.py


class Spot(models.Model):
    name = models.CharField("スポット名", max_length=100)
    latitude = models.FloatField("緯度")
    longitude = models.FloatField("経度")
    cost = models.IntegerField("費用", default=0)
    note = models.TextField("説明", blank=True)
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="spots")
    stay_time = models.IntegerField("滞在時間（分）", default=30)
    image1 = models.ImageField(upload_to="spot_images/", blank=True, null=True)
    image2 = models.ImageField(upload_to="spot_images/", blank=True, null=True)

    def __str__(self):
        return self.name


