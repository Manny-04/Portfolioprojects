from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from .models import Vote, Staff, Department, Team, HealthSession
class UserRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(max_length=100, required=True, label="Full name", widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, label="Email", widget=forms.EmailInput(attrs={'class': 'form-control'}))
    username = forms.CharField(max_length=150, required=True, label="Username", widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    department = forms.ModelChoiceField(queryset=Department.objects.all(), required=True, empty_label="Select Department", widget=forms.Select(attrs={'class': 'form-select'}))
    team = forms.ModelChoiceField(queryset=Team.objects.none(), required=True, empty_label="Select Team", widget=forms.Select(attrs={'class': 'form-select'})) 
    class Meta:
        model = Staff 
        fields = ("username", "email", "full_name", "password", "department", "team")
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'department' in self.data:
            try:
                department_id = int(self.data.get('department'))
                self.fields['team'].queryset = Team.objects.filter(department_id=department_id).order_by('teamName')
            except (ValueError, TypeError):
                pass 
        elif self.instance.pk and self.instance.department:
             self.fields['team'].queryset = Team.objects.filter(department=self.instance.department).order_by('teamName')
    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"]
        )
        staff = Staff(
            user=user,
            staffName=self.cleaned_data.get("full_name"), 
            department=self.cleaned_data.get("department"),
            team=self.cleaned_data.get("team"),
            staffRole="Engineer" 
        )
        if commit:
            staff.save()
        return staff 
class VoteForm(forms.ModelForm):
    voteValue = forms.ChoiceField(
        choices=Vote.VOTE_CHOICES,
        widget=forms.RadioSelect,
        required=True,
        label="Current Status"
    )
    progress = forms.ChoiceField(
        choices=Vote.PROGRESS_CHOICES,
        widget=forms.RadioSelect,
        required=True,
        label="Trend"
    )
    class Meta:
        model = Vote
        fields = ["voteValue", "progress"]
class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder':'Password'}))
class SessionSelectionForm(forms.Form):
    session = forms.ModelChoiceField(
        queryset=HealthSession.objects.all().order_by("-date_created"), 
        label="Select Health Check Session",
        widget=forms.Select(attrs={'class': 'form-select mb-3'})
    )
class UserProfileUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    class Meta:
        model = User
        fields = ['username', 'email'] 
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['class'] = 'form-control'
class PasswordChangeCustomForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Old Password'})
        self.fields['new_password1'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'New Password'})
        self.fields['new_password2'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm New Password'})