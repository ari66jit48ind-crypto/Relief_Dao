from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('donor', 'Donor'),
        ('ngo', 'NGO / Relief Worker'),
        ('validator', 'Validator'),
        ('community', 'Community / DAO Member'),
        ('admin', 'Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='donor')
    organization = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    wallet_address = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class DisasterProject(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('pending', 'Pending Approval'),
        ('rejected', 'Rejected'),
    ]
    CATEGORY_CHOICES = [
        ('flood', 'Flood'),
        ('earthquake', 'Earthquake'),
        ('cyclone', 'Cyclone'),
        ('drought', 'Drought'),
        ('fire', 'Wildfire'),
        ('other', 'Other'),
    ]
    title = models.CharField(max_length=300)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    target_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    raised_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    beneficiaries = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    cover_image = models.ImageField(upload_to='projects/', blank=True, null=True)
    ipfs_hash = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.title

    @property
    def progress_percent(self):
        if self.target_amount > 0:
            return min(int((self.raised_amount / self.target_amount) * 100), 100)
        return 0


class Milestone(models.Model):
    project = models.ForeignKey(DisasterProject, on_delete=models.CASCADE, related_name='milestones')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    order = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.project.title} - {self.title}"


class Donation(models.Model):
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='donations')
    project = models.ForeignKey(DisasterProject, on_delete=models.CASCADE, related_name='donations')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_hash = models.CharField(max_length=100, blank=True)
    message = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.donor.username} → {self.project.title}: ₹{self.amount}"


class ProofDocument(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('fraud', 'Flagged as Fraud'),
    ]
    project = models.ForeignKey(DisasterProject, on_delete=models.CASCADE, related_name='proofs')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    document = models.FileField(upload_to='proofs/')
    doc_type = models.CharField(max_length=50, default='image')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    gps_lat = models.FloatField(null=True, blank=True)
    gps_lng = models.FloatField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ipfs_hash = models.CharField(max_length=100, blank=True)
    ai_score = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_proofs')
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Proof: {self.title} ({self.status})"


class VotingProposal(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('passed', 'Passed'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]
    title = models.CharField(max_length=300)
    description = models.TextField()
    project = models.ForeignKey(DisasterProject, on_delete=models.CASCADE, related_name='proposals', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    votes_yes = models.IntegerField(default=0)
    votes_no = models.IntegerField(default=0)
    snapshot_link = models.URLField(blank=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def total_votes(self):
        return self.votes_yes + self.votes_no

    @property
    def yes_percent(self):
        if self.total_votes > 0:
            return int((self.votes_yes / self.total_votes) * 100)
        return 0


class Vote(models.Model):
    proposal = models.ForeignKey(VotingProposal, on_delete=models.CASCADE, related_name='votes')
    voter = models.ForeignKey(User, on_delete=models.CASCADE)
    vote_choice = models.CharField(max_length=10, choices=[('yes', 'Yes'), ('no', 'No')])
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('proposal', 'voter')

    def __str__(self):
        return f"{self.voter.username} voted {self.vote_choice} on {self.proposal.title}"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('donation', 'Donation'),
        ('fund_release', 'Fund Release'),
        ('refund', 'Refund'),
    ]
    tx_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_transactions')
    to_project = models.ForeignKey(DisasterProject, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    tx_hash = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default='completed')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tx_type}: ₹{self.amount}"
