from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),

    # Projects
    path('projects/', views.project_list, name='project_list'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/create/', views.create_project, name='create_project'),
    path('projects/<int:pk>/approve/', views.approve_project, name='approve_project'),

    # Donations
    path('projects/<int:pk>/donate/', views.donate, name='donate'),

    # Proofs
    path('projects/<int:project_pk>/proof/upload/', views.upload_proof, name='upload_proof'),
    path('proofs/<int:pk>/review/', views.review_proof, name='review_proof'),

    # Voting
    path('proposals/<int:pk>/vote/', views.vote_proposal, name='vote_proposal'),

    # Admin
    path('admin-actions/verify-ngo/<int:user_pk>/', views.verify_ngo, name='verify_ngo'),
]
