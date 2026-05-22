# from django.urls import path, include
# from rest_framework.routers import DefaultRouter
# from workflow.views import (
#     UserViewSet, EmployeeClaimView, EmployeeClaimDetailView,
#     SubmitClaimView, EvidenceUploadView, EvidenceListView, EvidenceDeleteView,
#     CheckEvidenceReuseView, FlagEvidenceReuseView, ReviewerClaimsListView,
#     ReviewClaimDecisionView, AddReviewerCommentView, ClaimsHistoryView,
#     ControllerClaimsListView, FinalizeClaimView, AdjustClaimView,
#     ClaimAuditLogView, HealthCheckView
# )

# router = DefaultRouter()
# router.register(r'users', UserViewSet)

# urlpatterns = [
#     path('', include(router.urls)),
#     path('health/', HealthCheckView.as_view(), name='health-check'),
    
#     # Employee
#     path('claims/', EmployeeClaimView.as_view(), name='employee-claims'),
#     path('claims/<uuid:pk>/', EmployeeClaimDetailView.as_view(), name='employee-claim-detail'),
#     path('claims/<uuid:id>/submit/', SubmitClaimView.as_view(), name='submit-claim'),
#     path('claims/<uuid:id>/evidence/', EvidenceUploadView.as_view(), name='evidence-upload'),
#     path('claims/<uuid:id>/evidence-list/', EvidenceListView.as_view(), name='evidence-list'),
#     path('claims/<uuid:id>/evidence/<uuid:evidence_id>/', EvidenceDeleteView.as_view(), name='evidence-delete'),
    
#     # Reviewer
#     path('reviewer/claims/', ReviewerClaimsListView.as_view(), name='reviewer-claims'),
#     path('claims/<uuid:id>/review/', ReviewClaimDecisionView.as_view(), name='reviewer-decision'),
#     path('claims/<uuid:id>/comment/', AddReviewerCommentView.as_view(), name='reviewer-comment'),
#     path('evidence/<uuid:id>/check-reuse/', CheckEvidenceReuseView.as_view(), name='check-evidence-reuse'),
#     path('evidence/flag-reuse/', FlagEvidenceReuseView.as_view(), name='flag-evidence-reuse'),
    
#     # Controller
#     path('controller/claims/', ControllerClaimsListView.as_view(), name='controller-claims'),
#     path('claims/<uuid:id>/finalize/', FinalizeClaimView.as_view(), name='finalize-claim'),
#     path('claims/<uuid:id>/adjust/', AdjustClaimView.as_view(), name='adjust-claim'),
    
#     # Timeline
#     path('claims/<uuid:id>/history/', ClaimsHistoryView.as_view(), name='claim-history'),
#     path('claims/<uuid:id>/audit/', ClaimAuditLogView.as_view(), name='claim-audit'),
# ]

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from workflow.views import (
    UserViewSet, EmployeeClaimView, EmployeeClaimDetailView,
    SubmitClaimView, EvidenceView, EvidenceDetailView, EvidenceDeleteView,
    CheckEvidenceReuseView, FlagEvidenceReuseView, ReviewerClaimsListView,
    ReviewClaimDecisionView, AddReviewerCommentView, ClaimsHistoryView,
    ControllerClaimsListView, FinalizeClaimView, AdjustClaimView,
    ClaimAuditLogView, HealthCheckView
)

router = DefaultRouter()
router.register(r'users', UserViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('health/', HealthCheckView.as_view(), name='health-check'),
    
    # Employee Endpoints
    path('claims/', EmployeeClaimView.as_view(), name='employee-claims'),
    path('claims/<uuid:pk>/', EmployeeClaimDetailView.as_view(), name='employee-claim-detail'),
    path('claims/<uuid:id>/submit/', SubmitClaimView.as_view(), name='submit-claim'),
    path('claims/<uuid:id>/evidence/', EvidenceView.as_view(), name='evidence-collection'),
    path('claims/<uuid:id>/evidence/<uuid:evidence_id>/', EvidenceDetailView.as_view(), name='evidence-detail'),
    path('claims/<uuid:id>/evidence/<uuid:evidence_id>/delete/', EvidenceDeleteView.as_view(), name='evidence-delete'),
    
    # Reviewer Endpoints
    path('reviewer/claims/', ReviewerClaimsListView.as_view(), name='reviewer-claims'),
    path('claims/<uuid:id>/review/', ReviewClaimDecisionView.as_view(), name='reviewer-decision'),
    path('claims/<uuid:id>/comment/', AddReviewerCommentView.as_view(), name='reviewer-comment'),
    path('evidence/<uuid:id>/check-reuse/', CheckEvidenceReuseView.as_view(), name='check-evidence-reuse'),
    path('evidence/flag-reuse/', FlagEvidenceReuseView.as_view(), name='flag-evidence-reuse'),
    
    # Controller Endpoints
    path('controller/claims/', ControllerClaimsListView.as_view(), name='controller-claims'),
    path('claims/<uuid:id>/finalize/', FinalizeClaimView.as_view(), name='finalize-claim'),
    path('claims/<uuid:id>/adjust/', AdjustClaimView.as_view(), name='adjust-claim'),
    
    # Audit & History Endpoints
    path('claims/<uuid:id>/history/', ClaimsHistoryView.as_view(), name='claim-history'),
    path('claims/<uuid:id>/audit/', ClaimAuditLogView.as_view(), name='claim-audit'),
]