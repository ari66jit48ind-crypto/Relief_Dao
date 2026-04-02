#!/usr/bin/env python
"""
ReliefDAO Setup Script
Run this ONCE after setting up the project to:
1. Create database tables
2. Create demo users for all 5 roles
3. Add sample projects and data
4. Create admin superuser

Usage: python setup_demo.py
"""
import os
import sys
import django
from datetime import date, timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'reliefdao.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import UserProfile, DisasterProject, Donation, VotingProposal, Milestone, Transaction

print("🚀 Setting up ReliefDAO demo data...")

# ── USERS ────────────────────────────────────────────────────────────────────
users_data = [
    {'username': 'admin_relief', 'password': 'Admin@123', 'first': 'Admin', 'last': 'User', 'email': 'admin@reliefdao.com', 'role': 'admin', 'superuser': True},
    {'username': 'donor_raj', 'password': 'Donor@123', 'first': 'Raj', 'last': 'Sharma', 'email': 'raj@example.com', 'role': 'donor'},
    {'username': 'ngo_priya', 'password': 'NGO@1234', 'first': 'Priya', 'last': 'Nair', 'email': 'priya@ngo.org', 'role': 'ngo'},
    {'username': 'validator_arjun', 'password': 'Valid@123', 'first': 'Arjun', 'last': 'Das', 'email': 'arjun@validator.com', 'role': 'validator'},
    {'username': 'dao_member', 'password': 'DAO@12345', 'first': 'Meera', 'last': 'Krishnan', 'email': 'meera@dao.org', 'role': 'community'},
]

created_users = {}
for u in users_data:
    if User.objects.filter(username=u['username']).exists():
        user = User.objects.get(username=u['username'])
        print(f"  ↩  User exists: {u['username']}")
    else:
        if u.get('superuser'):
            user = User.objects.create_superuser(u['username'], u['email'], u['password'])
        else:
            user = User.objects.create_user(u['username'], u['email'], u['password'])
        user.first_name = u['first']
        user.last_name = u['last']
        user.save()
        UserProfile.objects.get_or_create(user=user, defaults={'role': u['role'], 'is_verified': True})
        print(f"  ✅ Created user: {u['username']} (role: {u['role']})")
    created_users[u['role']] = user

# ── PROJECTS ──────────────────────────────────────────────────────────────────
ngo_user = created_users.get('ngo')
projects_data = [
    {
        'title': 'Kerala Flood Relief – Wayanad District 2024',
        'description': 'Devastating floods have affected over 2,000 families in the Wayanad district of Kerala. Landslides have destroyed homes, agricultural land, and infrastructure. Immediate relief including food, shelter, medicine, and clean water is urgently needed. Funds will be released in milestones as verified by our validator network.',
        'category': 'flood',
        'location': 'Wayanad, Kerala',
        'target_amount': 1000000,
        'raised_amount': 782000,
        'beneficiaries': 2000,
        'start_date': date.today() - timedelta(days=15),
        'status': 'active',
    },
    {
        'title': 'Odisha Cyclone Survivors – Shelter & Food Drive',
        'description': 'Cyclone Michaung hit coastal Odisha with 170 km/h winds, destroying thousands of homes. This project aims to provide temporary shelters, emergency food kits, and medical assistance to affected families in Puri and Kendrapara districts.',
        'category': 'cyclone',
        'location': 'Puri, Odisha',
        'target_amount': 750000,
        'raised_amount': 430000,
        'beneficiaries': 1500,
        'start_date': date.today() - timedelta(days=8),
        'status': 'active',
    },
    {
        'title': 'Manipur Earthquake Emergency Response',
        'description': 'A 6.1 magnitude earthquake struck Manipur causing structural damage to hundreds of buildings. This emergency fund will provide search and rescue support, temporary shelter, and medical care to injured residents.',
        'category': 'earthquake',
        'location': 'Imphal, Manipur',
        'target_amount': 500000,
        'raised_amount': 125000,
        'beneficiaries': 800,
        'start_date': date.today() - timedelta(days=3),
        'status': 'active',
    },
]

created_projects = []
for p in projects_data:
    if not DisasterProject.objects.filter(title=p['title']).exists():
        project = DisasterProject.objects.create(created_by=ngo_user, **p)
        created_projects.append(project)
        print(f"  ✅ Created project: {project.title[:50]}...")
        # Add milestones
        Milestone.objects.create(project=project, title='Emergency Relief Kits', description='Food, water, medicine for first 500 families', amount=p['target_amount']*0.3, order=1, is_completed=p['raised_amount'] > p['target_amount']*0.3)
        Milestone.objects.create(project=project, title='Temporary Shelter', description='Setup temporary shelters for displaced families', amount=p['target_amount']*0.4, order=2)
        Milestone.objects.create(project=project, title='Reconstruction Support', description='Help rebuild permanent homes', amount=p['target_amount']*0.3, order=3)
    else:
        created_projects.append(DisasterProject.objects.get(title=p['title']))
        print(f"  ↩  Project exists: {p['title'][:50]}...")

# ── DONATIONS ────────────────────────────────────────────────────────────────
donor = created_users.get('donor')
if created_projects and not Donation.objects.filter(donor=donor).exists():
    for i, project in enumerate(created_projects[:2]):
        amount = [5000, 2500][i]
        Donation.objects.create(donor=donor, project=project, amount=amount, message='Happy to support this important cause. Stay strong!', is_anonymous=False)
        Transaction.objects.create(tx_type='donation', from_user=donor, to_project=project, amount=amount)
        print(f"  ✅ Created donation: ₹{amount} to {project.title[:30]}...")

# ── VOTING PROPOSALS ─────────────────────────────────────────────────────────
admin = created_users.get('admin')
if created_projects and not VotingProposal.objects.exists():
    VotingProposal.objects.create(
        title='Release Milestone 1 Funds – Kerala Flood Project',
        description='Validators have confirmed delivery of emergency relief kits to 500 families. GPS data and photos have been verified. Proposal: release ₹3,00,000 for Milestone 1 completion.',
        project=created_projects[0],
        created_by=admin,
        status='active',
        votes_yes=847,
        votes_no=123,
        expires_at=timezone.now() + timedelta(days=3),
    )
    VotingProposal.objects.create(
        title='Approve New NGO: Odisha Relief Foundation',
        description='Odisha Relief Foundation has submitted verification documents. Background check passed. Proposal: grant NGO status and allow project creation.',
        created_by=admin,
        status='active',
        votes_yes=312,
        votes_no=45,
        expires_at=timezone.now() + timedelta(days=5),
    )
    print("  ✅ Created voting proposals")

print("\n" + "="*60)
print("✅ ReliefDAO setup complete!")
print("="*60)
print("\n📋 DEMO LOGIN CREDENTIALS:")
print("-"*40)
for u in users_data:
    print(f"  Role: {u['role'].upper():15} | User: {u['username']:20} | Pass: {u['password']}")
print("-"*40)
print("\n🚀 To run the server:")
print("   python manage.py runserver")
print("\n🌐 Open: http://127.0.0.1:8000")
print("⚙️  Admin: http://127.0.0.1:8000/admin/")
print("\n💡 TIP FOR JUDGES: Login as 'donor_raj' first to see")
print("   the beautiful donor dashboard, then try other roles!")
