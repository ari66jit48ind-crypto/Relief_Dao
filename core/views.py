from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.http import JsonResponse
from .models import (
    UserProfile, DisasterProject, Donation, ProofDocument,
    VotingProposal, Vote, Transaction, Milestone
)
from .forms import (
    RegisterForm, LoginForm, ProjectForm, ProofUploadForm,
    DonationForm, VoteForm, UserProfileForm
)
import json


# ─── HOME PAGE ───────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    stats = {
        'total_raised': Donation.objects.aggregate(t=Sum('amount'))['t'] or 0,
        'projects': DisasterProject.objects.filter(status='active').count(),
        'donors': User.objects.filter(profile__role='donor').count(),
        'beneficiaries': DisasterProject.objects.aggregate(t=Sum('beneficiaries'))['t'] or 0,
    }
    active_projects = DisasterProject.objects.filter(status='active').order_by('-created_at')[:6]
    return render(request, 'core/home.html', {'stats': stats, 'projects': active_projects})


# ─── AUTH ─────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role', 'donor')
            UserProfile.objects.create(user=user, role=role)
            login(request, user)
            messages.success(request, f'Welcome to ReliefDAO, {user.first_name}! Your account is ready.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


# ─── DASHBOARD (ROLE-BASED) ───────────────────────────────────────────────────

@login_required
def dashboard(request):
    profile = request.user.profile
    role = profile.role
    ctx = {'profile': profile, 'role': role}

    if role == 'donor':
        ctx['my_donations'] = Donation.objects.filter(donor=request.user).order_by('-created_at')[:5]
        ctx['total_donated'] = Donation.objects.filter(donor=request.user).aggregate(t=Sum('amount'))['t'] or 0
        ctx['active_projects'] = DisasterProject.objects.filter(status='active').order_by('-created_at')[:4]
        ctx['recent_votes'] = VotingProposal.objects.filter(status='active').order_by('-created_at')[:3]
        return render(request, 'core/dashboard_donor.html', ctx)

    elif role == 'ngo':
        ctx['my_projects'] = DisasterProject.objects.filter(created_by=request.user).order_by('-created_at')
        ctx['total_raised'] = Donation.objects.filter(project__created_by=request.user).aggregate(t=Sum('amount'))['t'] or 0
        ctx['pending_proofs'] = ProofDocument.objects.filter(uploaded_by=request.user, status='pending').count()
        return render(request, 'core/dashboard_ngo.html', ctx)

    elif role == 'validator':
        ctx['pending_proofs'] = ProofDocument.objects.filter(status='pending').order_by('-uploaded_at')[:10]
        ctx['approved_count'] = ProofDocument.objects.filter(reviewed_by=request.user, status='approved').count()
        ctx['rejected_count'] = ProofDocument.objects.filter(reviewed_by=request.user, status='rejected').count()
        return render(request, 'core/dashboard_validator.html', ctx)

    elif role == 'community':
        ctx['active_proposals'] = VotingProposal.objects.filter(status='active').order_by('-created_at')
        ctx['my_votes'] = Vote.objects.filter(voter=request.user).select_related('proposal')
        ctx['passed_proposals'] = VotingProposal.objects.filter(status='passed').count()
        return render(request, 'core/dashboard_community.html', ctx)

    elif role == 'admin' or request.user.is_superuser:
        ctx['total_users'] = User.objects.count()
        ctx['total_projects'] = DisasterProject.objects.count()
        ctx['total_raised'] = Donation.objects.aggregate(t=Sum('amount'))['t'] or 0
        ctx['pending_ngos'] = UserProfile.objects.filter(role='ngo', is_verified=False).count()
        ctx['all_projects'] = DisasterProject.objects.order_by('-created_at')[:10]
        ctx['recent_transactions'] = Transaction.objects.order_by('-created_at')[:10]
        ctx['all_proofs'] = ProofDocument.objects.filter(status='pending').count()
        return render(request, 'core/dashboard_admin.html', ctx)

    return render(request, 'core/dashboard_donor.html', ctx)


# ─── PROJECTS ─────────────────────────────────────────────────────────────────

def project_list(request):
    projects = DisasterProject.objects.filter(status='active').order_by('-created_at')
    category = request.GET.get('category', '')
    search = request.GET.get('search', '')
    if category:
        projects = projects.filter(category=category)
    if search:
        projects = projects.filter(Q(title__icontains=search) | Q(location__icontains=search))
    return render(request, 'core/projects.html', {'projects': projects, 'category': category, 'search': search})


def project_detail(request, pk):
    project = get_object_or_404(DisasterProject, pk=pk)
    proofs = project.proofs.filter(status='approved')
    milestones = project.milestones.order_by('order')
    recent_donations = project.donations.order_by('-created_at')[:5]
    donate_form = DonationForm()
    return render(request, 'core/project_detail.html', {
        'project': project, 'proofs': proofs,
        'milestones': milestones, 'recent_donations': recent_donations,
        'donate_form': donate_form,
    })


@login_required
def create_project(request):
    if request.user.profile.role not in ('ngo', 'admin') and not request.user.is_superuser:
        messages.error(request, 'Only NGO accounts can create relief projects.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            messages.success(request, f'Project "{project.title}" submitted for approval!')
            return redirect('dashboard')
    else:
        form = ProjectForm()
    return render(request, 'core/create_project.html', {'form': form})


# ─── DONATIONS ────────────────────────────────────────────────────────────────

@login_required
def donate(request, pk):
    project = get_object_or_404(DisasterProject, pk=pk, status='active')
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user
            donation.project = project
            donation.save()
            project.raised_amount += donation.amount
            project.save()
            Transaction.objects.create(
                tx_type='donation',
                from_user=request.user,
                to_project=project,
                amount=donation.amount,
                note=f'Donation to {project.title}'
            )
            messages.success(request, f'Thank you! ₹{donation.amount} donated successfully to {project.title}.')
            return redirect('project_detail', pk=pk)
    return redirect('project_detail', pk=pk)


# ─── PROOF UPLOAD ─────────────────────────────────────────────────────────────

@login_required
def upload_proof(request, project_pk):
    project = get_object_or_404(DisasterProject, pk=project_pk)
    if request.method == 'POST':
        form = ProofUploadForm(request.POST, request.FILES)
        if form.is_valid():
            proof = form.save(commit=False)
            proof.project = project
            proof.uploaded_by = request.user
            proof.save()
            messages.success(request, 'Proof uploaded successfully! It will be reviewed by validators.')
            return redirect('dashboard')
    else:
        form = ProofUploadForm()
    return render(request, 'core/upload_proof.html', {'form': form, 'project': project})


# ─── VALIDATOR ACTIONS ───────────────────────────────────────────────────────

@login_required
def review_proof(request, pk):
    if request.user.profile.role not in ('validator', 'admin') and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    proof = get_object_or_404(ProofDocument, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ('approved', 'rejected', 'fraud'):
            proof.status = action
            proof.reviewed_by = request.user
            proof.reviewed_at = timezone.now()
            proof.save()
            messages.success(request, f'Proof marked as {action}.')
    return redirect('dashboard')


# ─── VOTING ──────────────────────────────────────────────────────────────────

@login_required
def vote_proposal(request, pk):
    proposal = get_object_or_404(VotingProposal, pk=pk, status='active')
    if Vote.objects.filter(proposal=proposal, voter=request.user).exists():
        messages.warning(request, 'You have already voted on this proposal.')
        return redirect('dashboard')
    if request.method == 'POST':
        choice = request.POST.get('vote_choice')
        if choice in ('yes', 'no'):
            Vote.objects.create(proposal=proposal, voter=request.user, vote_choice=choice)
            if choice == 'yes':
                proposal.votes_yes += 1
            else:
                proposal.votes_no += 1
            proposal.save()
            messages.success(request, f'Your vote has been recorded!')
    return redirect('dashboard')


# ─── PROFILE ─────────────────────────────────────────────────────────────────

@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'core/profile.html', {'form': form, 'profile': profile})


# ─── ADMIN ACTIONS ───────────────────────────────────────────────────────────

@login_required
def verify_ngo(request, user_pk):
    if not (request.user.is_superuser or request.user.profile.role == 'admin'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    profile = get_object_or_404(UserProfile, user__pk=user_pk)
    profile.is_verified = True
    profile.save()
    messages.success(request, f'{profile.user.username} NGO verified!')
    return redirect('dashboard')


@login_required
def approve_project(request, pk):
    if not (request.user.is_superuser or request.user.profile.role == 'admin'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    project = get_object_or_404(DisasterProject, pk=pk)
    project.status = 'active'
    project.save()
    messages.success(request, f'Project "{project.title}" approved and is now live!')
    return redirect('dashboard')
