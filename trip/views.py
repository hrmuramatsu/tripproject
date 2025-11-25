# trip/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .models import Plan, Spot
from .forms import PlanForm, SpotForm, SignupForm
from django.http import JsonResponse
from django.db.models import Q
from django.template.loader import get_template
from django.db.models import Count
from .utils import make_route
from .utils import make_route_with_distance
from .utils import make_route_with_time_and_stay
import json
from .models import Plan, Spot, PlanViewHistory


# トップページ
def home(request):

    # 公開プラン
    public_plans = Plan.objects.filter(is_public=True).order_by('-created_at')[:10]

    # 全ユーザーの人気プラン（閲覧数の多い順）
    popular_plans = (
        Plan.objects
        .filter(is_public=True)
        .annotate(view_count=Count("planviewhistory"))
        .order_by('-view_count')[:5]
    )

    # ログインしている場合：自分の閲覧履歴からおすすめ
    recommended = []
    if request.user.is_authenticated:
        user_history = (
            PlanViewHistory.objects
            .filter(user=request.user)
            .values_list("plan_id", flat=True)
        )

        if user_history:
            # 閲覧したプランに似たユーザーが見ているプランをおすすめに
            recommended = (
                Plan.objects.filter(is_public=True)
                .exclude(id__in=user_history)
                .annotate(view_count=Count("planviewhistory"))
                .order_by('-view_count')[:5]
            )

    return render(request, "trip/home.html", {
        "public_plans": public_plans,
        "popular_plans": popular_plans,
        "recommended": recommended,
    })





def map_view(request, plan_id):
    plan = get_object_or_404(Plan, pk=plan_id)
    spots = Spot.objects.filter(plan=plan)
    return render(request, 'trip/map.html', {'plan': plan, 'spots': spots})


# 認証（ログイン）
def login_view(request):
    error = None
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('plan_list')
        else:
            error = "ユーザー名かパスワードが間違っています。"
    else:
        form = AuthenticationForm()
    return render(request, 'trip/login.html', {'form': form, 'error': error})

# ログアウト
def logout_view(request):
    logout(request)
    return redirect('home')

# サインアップ
def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('plan_list')  # 新規ユーザー登録後、プラン一覧ページへ
    else:
        form = SignupForm()
    return render(request, 'trip/signup.html', {'form': form})

# 旅行計画一覧


# views.py

from django.contrib.auth.decorators import login_required

@login_required
def plan_list(request):
    plans = Plan.objects.filter(user=request.user)  # ← ここを変更！
    return render(request, "trip/plan_list.html", {"plans": plans})



    return render(request, "trip/plan_list.html", {"plans": plans})

# 旅行計画詳細
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, id=pk)

    # 履歴保存
    if request.user.is_authenticated:
        PlanViewHistory.objects.create(user=request.user, plan=plan)

    # スポット取得
    spots = Spot.objects.filter(plan=plan)
    return render(request, "trip/plan_detail.html", {
        "plan": plan,
        "spots": spots,
    })



# ぷランの削除
@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(Plan, pk=pk)

    # 作成者以外はアクセス不可
    if plan.user != request.user:
        return HttpResponse("このプランを削除する権限がありません。")

    if request.method == "POST":
        plan.delete()
        return redirect('plan_list')  # 一覧ページへ戻る

    return render(request, 'trip/plan_delete_confirm.html', {"plan": plan})

# 旅行計画作成
@login_required
def plan_create(request):
    if request.method == "POST":
        form = PlanForm(request.POST, request.FILES)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.user = request.user
            plan.save()
            return redirect('plan_list')
    else:
        form = PlanForm()
    return render(request, 'trip/plan_create.html', {'form': form})

# 旅行計画編集

# 地図表示


@login_required
def plan_edit(request, pk):
    plan = get_object_or_404(Plan, id=pk)

    if request.method == "POST":
        form = PlanForm(request.POST, request.FILES, instance=plan)
        if form.is_valid():
            form.save()
            return redirect('plan_detail', pk=pk)
    else:
        form = PlanForm(instance=plan)

    return render(request, "trip/plan_edit.html", {"form": form, "plan": plan})


@login_required
def plan_map(request, pk):
    plan = get_object_or_404(Plan, pk=pk)
    spots = plan.spots.all()  # ← 追加！

    return render(request, "trip/map.html", {
        "plan": plan,
        "spots": spots,   # ← これが重要
    })




def place_edit(request, pk):
    # とりあえず仮
    return HttpResponse("place_edit 動作OK")

def place_delete(request, pk):
    return HttpResponse("place_delete 動作OK")

def place_add(request, plan_id):
    return HttpResponse("place_add 動作OK")




# スポット情報を追加する



@login_required
def spot_add(request, plan_id):
    plan = get_object_or_404(Plan, pk=plan_id, user=request.user)

    if request.method == 'POST':
        form = SpotForm(request.POST, request.FILES)
        if form.is_valid():
            spot = form.save(commit=False)
            spot.plan = plan
            spot.save()
            return redirect('plan_detail', pk=plan.id)
    else:
        form = SpotForm()

    return render(request, 'trip/spot_form.html', {'form': form, 'plan': plan})



# スポットを地図に追加（Ajax）
@login_required
def add_spot_ajax(request, plan_id):
    if request.method == 'POST':
        plan = get_object_or_404(Plan, pk=plan_id, user=request.user)
        name = request.POST.get('name')
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')
        cost = request.POST.get('cost', 0)
        note = request.POST.get('note', '')

        spot = Spot.objects.create(
            plan=plan,
            name=name,
            latitude=lat,
            longitude=lng,
            cost=cost,
            note=note
        )
        return JsonResponse({
            'id': spot.id,
            'name': spot.name,
            'lat': spot.latitude,
            'lng': spot.longitude,
            'cost': spot.cost,
            'note': spot.note
        })
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def spot_info(request, spot_id):
    spot = get_object_or_404(Spot, pk=spot_id, plan__user=request.user)
    return render(request, 'trip/spot_info.html', {'spot': spot})

@login_required
def spot_detail(request, pk):
    spot = get_object_or_404(Spot, pk=pk, plan__user=request.user)
    return render(request, 'trip/spot_detail.html', {'spot': spot})

@login_required
def spot_edit(request, pk):
    spot = get_object_or_404(Spot, pk=pk, plan__user=request.user)
    plan = spot.plan

    if request.method == 'POST':
        form = SpotForm(request.POST, request.FILES, instance=spot)
        if form.is_valid():
            form.save()
            return redirect('plan_detail', pk=plan.pk)
    else:
        form = SpotForm(instance=spot)

    return render(request, 'trip/spot_form.html', {
        'form': form,
        'spot': spot,
        'plan': plan,
    })


@login_required
def spot_delete(request, pk):
    spot = get_object_or_404(Spot, pk=pk, plan__user=request.user)
    plan_id = spot.plan.pk
    spot.delete()
    return redirect('plan_detail', pk=plan_id)


# ルート



def route_recommend(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id)
    spots = list(plan.spots.all())

    # --- POST でスタート地点が来たら ---
    start_lat = request.POST.get("start_lat")
    start_lng = request.POST.get("start_lng")

    if start_lat and start_lng:
        start_spot = Spot(
            name="出発地点（地図で選択）",
            latitude=float(start_lat),
            longitude=float(start_lng)
        )
        # スタート地点を先頭に追加
        spots = [start_spot] + spots

    # --- ルート計算 ---
    route, distances, total_distance = make_route_with_distance(spots)

    return render(request, "trip/route_recommend.html", {
        "plan": plan,
        "route": route,
        "distances": distances,
        "total_distance": total_distance,
    })

def route_recommend_time(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id)
    spots = list(plan.spots.all())

    # --- リセットボタンが押されたら start地点を削除 ---
    if request.POST.get("reset_start"):
        request.session.pop("start_lat", None)
        request.session.pop("start_lng", None)

    # --- セッション or POST ---
    start_lat = request.POST.get("start_lat") or request.session.get("start_lat")
    start_lng = request.POST.get("start_lng") or request.session.get("start_lng")

    # --- POSTで来た場合はセッションへ保存 ---
    if request.POST.get("start_lat") and request.POST.get("start_lng"):
        request.session["start_lat"] = request.POST.get("start_lat")
        request.session["start_lng"] = request.POST.get("start_lng")

    # --- 交通手段 ---
    mode = request.POST.get("mode", "car")

    # --- start地点があればスポットリストの先頭に置く ---
    if start_lat and start_lng:
        start_spot = {
            "name": "出発地点（地図で選択）",
            "latitude": float(start_lat),
            "longitude": float(start_lng),
            "stay_time": 0,   # ← Spotを作らず辞書にするからOK
        }
        # Spotモデルは .latitude / .longitude なので統一のため属性に合わせる
        class Obj: pass
        o = Obj()
        o.name = start_spot["name"]
        o.latitude = start_spot["latitude"]
        o.longitude = start_spot["longitude"]
        o.stay_time = 0
        spots = [o] + spots

    # --- ルート計算 ---
    route, distances, move_times, stay_times, total_distance, total_time = \
        make_route_with_time_and_stay(spots, mode)

    return render(request, "trip/route_recommend_time.html", {
        "plan": plan,
        "route": route,
        "distances": distances,
        "move_times": move_times,
        "stay_times": stay_times,
        "total_distance": total_distance,
        "total_time": total_time,
        "mode": mode,
    })
