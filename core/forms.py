from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, DisasterProject, Donation, ProofDocument, VotingProposal, Vote


class RegisterForm(UserCreationForm):
    ROLE_CHOICES = [
        ('donor', 'Donor – I want to donate funds'),
        ('ngo', 'NGO / Relief Worker – I manage relief projects'),
        ('validator', 'Validator – I verify proof documents'),
        ('community', 'Community Member – I participate in DAO voting'),
    ]
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'placeholder': 'First name'}))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'placeholder': 'Last name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'your@email.com'}))
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect)
    organization = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={'placeholder': 'Organization name (optional)'}))

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'password1', 'password2', 'role', 'organization')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username', 'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('organization', 'phone', 'bio', 'avatar', 'wallet_address')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = DisasterProject
        fields = ('title', 'description', 'category', 'location', 'target_amount', 'beneficiaries', 'start_date', 'end_date', 'cover_image')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ('amount', 'message', 'is_anonymous')
        widgets = {
            'message': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Optional message of support...'}),
            'amount': forms.NumberInput(attrs={'placeholder': 'Enter amount (₹)', 'min': '10', 'step': '10'}),
        }


class ProofUploadForm(forms.ModelForm):
    class Meta:
        model = ProofDocument
        fields = ('title', 'document', 'gps_lat', 'gps_lng')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Flood damage photos - Village X'}),
            'gps_lat': forms.NumberInput(attrs={'placeholder': 'GPS Latitude (optional)', 'step': 'any'}),
            'gps_lng': forms.NumberInput(attrs={'placeholder': 'GPS Longitude (optional)', 'step': 'any'}),
        }


class VoteForm(forms.Form):
    vote_choice = forms.ChoiceField(choices=[('yes', 'Approve'), ('no', 'Reject')], widget=forms.RadioSelect)
