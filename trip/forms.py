from django import forms
from .models import Spot, Plan
from django.contrib.auth.models import User


class SpotForm(forms.ModelForm):
    class Meta:
        model = Spot
        fields = ['name', 'latitude', 'longitude', 'cost', 'note', 'stay_time']  # 緯度経度を含める

        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'スポット名'}),
            'latitude': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': '緯度'}),
            'longitude': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': '経度'}),
            'cost': forms.NumberInput(attrs={'placeholder': '費用'}),
            'note': forms.Textarea(attrs={'placeholder': 'メモ', 'rows': 2}),
            'stay_time': forms.NumberInput(attrs={'placeholder': '滞在時間（分）'}),
            'is_public': forms.CheckboxInput(),
        }


class PlanForm(forms.ModelForm):
    class Meta:
        model = Plan
        fields = ['title', 'description', 'start_date', 'end_date', 'is_public', "image1", "image2"]
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'プラン名'}),
            'description': forms.Textarea(attrs={'placeholder': '説明'}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class SignupForm(forms.Form):
    username = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'placeholder': 'ユーザー名'}))
    password = forms.CharField(max_length=100, required=True, widget=forms.PasswordInput(attrs={'placeholder': 'パスワード'}))
    password_confirm = forms.CharField(max_length=100, required=True, widget=forms.PasswordInput(attrs={'placeholder': 'パスワード（確認）'}))

    def clean_password_confirm(self):
        password = self.cleaned_data.get("password")
        password_confirm = self.cleaned_data.get("password_confirm")
        if password != password_confirm:
            raise forms.ValidationError("パスワードが一致しません。")
        return password_confirm

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password']
        )
        return user