from django.contrib import admin
from .models import UserProfile, DisasterProject, Donation, ProofDocument, VotingProposal, Vote, Transaction, Milestone

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_verified', 'created_at')
    list_filter = ('role', 'is_verified')

@admin.register(DisasterProject)
class DisasterProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'status', 'raised_amount', 'target_amount', 'created_by')
    list_filter = ('status', 'category')

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('donor', 'project', 'amount', 'created_at')

@admin.register(ProofDocument)
class ProofDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'status', 'uploaded_by', 'uploaded_at')
    list_filter = ('status',)

@admin.register(VotingProposal)
class VotingProposalAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'votes_yes', 'votes_no', 'expires_at')

admin.site.register(Vote)
admin.site.register(Transaction)
admin.site.register(Milestone)
