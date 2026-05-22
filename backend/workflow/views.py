# from rest_framework import viewsets, status, generics
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from rest_framework.parsers import MultiPartParser, FormParser
# from django.db import transaction
# from django.shortcuts import get_object_or_404
# from django.core.exceptions import ValidationError
# from django.utils import timezone

# from workflow.models import (
#     User, Claim, ClaimStatus, ClaimStatusHistory, 
#     ReviewerComment, AuditLog, Evidence, EvidenceFlag, PostFinalizationAdjustment
# )
# # Added ClaimStatusHistorySerializer to the import block below
# from workflow.serializers import (
#     UserSerializer, ClaimSerializer, EvidenceSerializer, 
#     EvidenceFlagSerializer, ReviewerCommentSerializer, AuditLogSerializer,
#     PostFinalizationAdjustmentSerializer, ClaimStatusHistorySerializer
# )
# from workflow.permissions import IsEmployee, IsReviewer, IsController, IsAnyRole

# class HealthCheckView(APIView):
#     def get(self, request):
#         return Response({"status": "healthy"}, status=status.HTTP_200_OK)

# class UserViewSet(viewsets.ModelViewSet):
#     queryset = User.objects.all()
#     serializer_class = UserSerializer

# class EmployeeClaimView(generics.ListCreateAPIView):
#     permission_classes = [IsEmployee]
#     serializer_class = ClaimSerializer

#     def get_queryset(self):
#         return Claim.objects.filter(employee=self.request.app_user)

#     def perform_create(self, serializer):
#         with transaction.atomic():
#             claim = serializer.save(employee=self.request.app_user, status=ClaimStatus.DRAFT)
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=self.request.app_user,
#                 action="CLAIM_CREATED",
#                 new_value={"claim_id": str(claim.id), "status": claim.status, "amount": float(claim.amount), "description": claim.description}
#             )

# class EmployeeClaimDetailView(generics.RetrieveUpdateDestroyAPIView):
#     permission_classes = [IsEmployee]
#     serializer_class = ClaimSerializer

#     def get_queryset(self):
#         return Claim.objects.filter(employee=self.request.app_user)

#     def perform_update(self, serializer):
#         claim = self.get_object()
#         if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
#             raise ValidationError("Claims can only be edited in DRAFT or CHANGES_REQUESTED status.")
        
#         old_val = {"amount": float(claim.amount), "description": claim.description}
#         with transaction.atomic():
#             updated_claim = serializer.save()
#             AuditLog.objects.create(
#                 claim=updated_claim,
#                 actor=self.request.app_user,
#                 action="CLAIM_EDITED",
#                 old_value=old_val,
#                 new_value={"amount": float(updated_claim.amount), "description": updated_claim.description}
#             )

# class SubmitClaimView(APIView):
#     permission_classes = [IsEmployee]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id, employee=request.app_user)
        
#         if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
#             return Response({"error": "Only claims in DRAFT or CHANGES_REQUESTED status can be submitted."}, status=status.HTTP_400_BAD_REQUEST)
        
#         ev_count = claim.evidences.count()
#         if ev_count < 1:
#             return Response({"error": "A claim cannot be submitted without at least one piece of evidence attached."}, status=status.HTTP_409_CONFLICT)
        
#         old_status = claim.status
#         new_status = ClaimStatus.SUBMITTED if old_status == ClaimStatus.DRAFT else ClaimStatus.RESUBMITTED
        
#         with transaction.atomic():
#             claim.status = new_status
#             claim.save()
            
#             ClaimStatusHistory.objects.create(
#                 claim=claim,
#                 old_status=old_status,
#                 new_status=new_status,
#                 changed_by=request.app_user
#             )
            
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="CLAIM_SUBMITTED",
#                 old_value={"status": old_status},
#                 new_value={"status": new_status}
#             )
            
#         return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

# class EvidenceUploadView(APIView):
#     permission_classes = [IsEmployee]
#     parser_classes = [MultiPartParser, FormParser]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id, employee=request.app_user)
#         if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
#             return Response({"error": "Evidence can only be uploaded in DRAFT or CHANGES_REQUESTED state."}, status=status.HTTP_409_CONFLICT)
        
#         file_obj = request.FILES.get('file')
#         if not file_obj:
#             return Response({"error": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)

#         with transaction.atomic():
#             evidence = Evidence(
#                 claim=claim,
#                 file=file_obj,
#                 mime_type=file_obj.content_type or "application/octet-stream",
#                 uploaded_by=request.app_user
#             )
#             evidence.save()
            
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="EVIDENCE_ATTACHED",
#                 new_value={"evidence_id": str(evidence.id), "file_name": evidence.file_name, "content_hash": evidence.content_hash}
#             )
            
#         return Response(EvidenceSerializer(evidence).data, status=status.HTTP_201_CREATED)

# class EvidenceListView(generics.ListAPIView):
#     permission_classes = [IsAnyRole]
#     serializer_class = EvidenceSerializer

#     def get_queryset(self):
#         claim_id = self.kwargs.get('id')
#         return Evidence.objects.filter(claim_id=claim_id)

# class EvidenceDeleteView(APIView):
#     permission_classes = [IsEmployee]

#     def delete(self, request, id, evidence_id):
#         claim = get_object_or_404(Claim, id=id, employee=request.app_user)
#         if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
#             return Response({"error": "Evidence can only be deleted in DRAFT or CHANGES_REQUESTED state."}, status=status.HTTP_409_CONFLICT)
        
#         evidence = get_object_or_404(Evidence, id=evidence_id, claim=claim)
        
#         with transaction.atomic():
#             ev_id = str(evidence.id)
#             ev_name = evidence.file_name
#             evidence.delete()
            
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="EVIDENCE_REMOVED",
#                 old_value={"evidence_id": ev_id, "file_name": ev_name}
#             )
            
#         return Response({"message": "Evidence removed successfully."}, status=status.HTTP_200_OK)

# class CheckEvidenceReuseView(APIView):
#     permission_classes = [IsReviewer]

#     def get(self, request, id):
#         evidence = get_object_or_404(Evidence, id=id)
#         duplicates = Evidence.objects.filter(content_hash=evidence.content_hash).exclude(claim=evidence.claim)
#         reused_claim_ids = list(duplicates.values_list('claim_id', flat=True))
        
#         return Response({
#             "primary_claim": str(evidence.claim_id),
#             "other_claims": [str(cid) for cid in reused_claim_ids],
#             "flagged": len(reused_claim_ids) > 0,
#             "content_hash": evidence.content_hash
#         }, status=status.HTTP_200_OK)

# class FlagEvidenceReuseView(APIView):
#     permission_classes = [IsReviewer]

#     def post(self, request):
#         serializer = EvidenceFlagSerializer(data=request.data)
#         if serializer.is_valid():
#             with transaction.atomic():
#                 flag = serializer.save(flagged_by=request.app_user)
#                 AuditLog.objects.create(
#                     claim=flag.primary_claim,
#                     actor=request.app_user,
#                     action="EVIDENCE_FLAGGED",
#                     new_value={"flag_id": str(flag.id), "evidence_id": str(flag.evidence.id), "reviewer_notes": flag.reviewer_notes}
#                 )
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class ReviewerClaimsListView(generics.ListAPIView):
#     permission_classes = [IsReviewer]
#     serializer_class = ClaimSerializer

#     def get_queryset(self):
#         return Claim.objects.filter(status__in=[ClaimStatus.SUBMITTED, ClaimStatus.RESUBMITTED])

# class ReviewClaimDecisionView(APIView):
#     permission_classes = [IsReviewer]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id)
#         if claim.status not in [ClaimStatus.SUBMITTED, ClaimStatus.RESUBMITTED]:
#             return Response({"error": "Reviewer can only review SUBMITTED or RESUBMITTED claims."}, status=status.HTTP_409_CONFLICT)
        
#         decision = request.data.get('decision')
#         remarks = request.data.get('remarks', '')
        
#         if decision not in [ClaimStatus.APPROVED, ClaimStatus.CHANGES_REQUESTED, ClaimStatus.REJECTED]:
#             return Response({"error": "Invalid review decision."}, status=status.HTTP_400_BAD_REQUEST)
        
#         if decision == ClaimStatus.APPROVED:
#             if claim.evidences.count() < 1:
#                 return Response({"error": "Claim requires at least 1 file to be approved."}, status=status.HTTP_409_CONFLICT)
#             if claim.amount > 100 and claim.evidences.count() < 1:
#                 return Response({"error": "Expense claims exceeding $100 require formal invoice evidence for approval."}, status=status.HTTP_409_CONFLICT)

#         old_status = claim.status
#         with transaction.atomic():
#             claim.status = decision
#             claim.save()
            
#             ClaimStatusHistory.objects.create(
#                 claim=claim,
#                 old_status=old_status,
#                 new_status=decision,
#                 changed_by=request.app_user,
#                 reason=remarks
#             )
            
#             if remarks:
#                 ReviewerComment.objects.create(
#                     claim=claim,
#                     reviewer=request.app_user,
#                     comment_text=remarks
#                 )
                
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="CLAIM_REVIEWED",
#                 old_value={"status": old_status},
#                 new_value={"status": decision, "remarks": remarks, "sufficiency_assessment": "Verified"}
#             )
            
#         return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

# class AddReviewerCommentView(APIView):
#     permission_classes = [IsReviewer]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id)
#         comment_text = request.data.get('comment')
#         if not comment_text:
#             return Response({"error": "Comment text is required."}, status=status.HTTP_400_BAD_REQUEST)

#         with transaction.atomic():
#             comment = ReviewerComment.objects.create(
#                 claim=claim,
#                 reviewer=request.app_user,
#                 comment_text=comment_text
#             )
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="COMMENT_ADDED",
#                 new_value={"comment": comment_text}
#             )
            
#         return Response(ReviewerCommentSerializer(comment).data, status=status.HTTP_201_CREATED)

# class ClaimsHistoryView(generics.ListAPIView):
#     permission_classes = [IsAnyRole]
#     serializer_class = ClaimStatusHistorySerializer

#     def get_queryset(self):
#         return ClaimStatusHistory.objects.filter(claim_id=self.kwargs.get('id')).order_by('changed_at')

# class ControllerClaimsListView(generics.ListAPIView):
#     permission_classes = [IsController]
#     serializer_class = ClaimSerializer
#     queryset = Claim.objects.all()

# class FinalizeClaimView(APIView):
#     permission_classes = [IsController]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id)
#         if claim.status != ClaimStatus.APPROVED:
#             return Response({"error": "Only APPROVED claims can be finalized."}, status=status.HTTP_409_CONFLICT)
        
#         old_status = claim.status
#         with transaction.atomic():
#             claim.status = ClaimStatus.FINALIZED
#             claim.finalized_at = timezone.now()
#             claim.save()
            
#             ClaimStatusHistory.objects.create(
#                 claim=claim,
#                 old_status=old_status,
#                 new_status=ClaimStatus.FINALIZED,
#                 changed_by=request.app_user,
#                 reason="Finalized by Controller"
#             )
            
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="CLAIM_FINALIZED",
#                 old_value={"status": old_status},
#                 new_value={"status": ClaimStatus.FINALIZED, "finalized_at": str(claim.finalized_at)}
#             )
            
#         return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

# class AdjustClaimView(APIView):
#     permission_classes = [IsController]

#     def post(self, request, id):
#         claim = get_object_or_404(Claim, id=id)
#         if claim.status != ClaimStatus.FINALIZED:
#             return Response({"error": "Only FINALIZED claims can be adjusted."}, status=status.HTTP_409_CONFLICT)
        
#         new_amount = request.data.get('amount')
#         reason = request.data.get('reason')
        
#         if not new_amount or not reason:
#             return Response({"error": "Amount and reason are required."}, status=status.HTTP_400_BAD_REQUEST)
        
#         old_amount = claim.amount
#         with transaction.atomic():
#             claim.amount = new_amount
#             claim.save()
            
#             adjustment = PostFinalizationAdjustment.objects.create(
#                 claim=claim,
#                 original_claim_amount=old_amount,
#                 adjusted_amount=new_amount,
#                 controller=request.app_user,
#                 reason=reason
#             )
            
#             AuditLog.objects.create(
#                 claim=claim,
#                 actor=request.app_user,
#                 action="CLAIM_ADJUSTED",
#                 old_value={"amount": float(old_amount)},
#                 new_value={"amount": float(new_amount), "reason": reason}
#             )
            
#         return Response(PostFinalizationAdjustmentSerializer(adjustment).data, status=status.HTTP_200_OK)

# class ClaimAuditLogView(generics.ListAPIView):
#     permission_classes = [IsAnyRole]
#     serializer_class = AuditLogSerializer

#     def get_queryset(self):
#         return AuditLog.objects.filter(claim_id=self.kwargs.get('id')).order_by('timestamp')





























from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import APIException
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from django.http import FileResponse

from workflow.models import (
    User, UserRole, Claim, ClaimStatus, ClaimStatusHistory, 
    ReviewerComment, AuditLog, Evidence, EvidenceFlag, PostFinalizationAdjustment
)
from workflow.serializers import (
    UserSerializer, ClaimSerializer, EvidenceSerializer, 
    EvidenceFlagSerializer, ReviewerCommentSerializer, AuditLogSerializer,
    PostFinalizationAdjustmentSerializer, ClaimStatusHistorySerializer
)
from workflow.permissions import IsEmployee, IsReviewer, IsController, IsAnyRole

# Custom exception to force a 409 Conflict response in DRF
class ConflictException(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'Conflict occurred due to state validation mismatch.'
    default_code = 'conflict'

class HealthCheckView(APIView):
    permission_classes = [IsAnyRole]
    
    def get(self, request):
        return Response({"status": "healthy"}, status=status.HTTP_200_OK)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

# Employee Views
class EmployeeClaimView(generics.ListCreateAPIView):
    permission_classes = [IsEmployee]
    serializer_class = ClaimSerializer

    def get_queryset(self):
        return Claim.objects.filter(employee=self.request.app_user)

    def perform_create(self, serializer):
        with transaction.atomic():
            claim = serializer.save(employee=self.request.app_user, status=ClaimStatus.DRAFT)
            AuditLog.objects.create(
                claim=claim,
                actor=self.request.app_user,
                action="CLAIM_CREATED",
                new_value={
                    "claim_id": str(claim.id), 
                    "status": claim.status, 
                    "amount": float(claim.amount), 
                    "description": claim.description
                }
            )

class EmployeeClaimDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsEmployee]
    serializer_class = ClaimSerializer

    def get_queryset(self):
        return Claim.objects.filter(employee=self.request.app_user)

    def perform_update(self, serializer):
        claim = self.get_object()
        if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
            raise ConflictException("Claims can only be edited in DRAFT or CHANGES_REQUESTED status.")
        
        old_val = {"amount": float(claim.amount), "description": claim.description}
        with transaction.atomic():
            updated_claim = serializer.save()
            AuditLog.objects.create(
                claim=updated_claim,
                actor=self.request.app_user,
                action="CLAIM_EDITED",
                old_value=old_val,
                new_value={
                    "amount": float(updated_claim.amount), 
                    "description": updated_claim.description
                }
            )

class SubmitClaimView(APIView):
    permission_classes = [IsEmployee]

    def post(self, request, id):
        claim = get_object_or_404(Claim, id=id, employee=request.app_user)
        
        if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
            return Response(
                {"error": "Only claims in DRAFT or CHANGES_REQUESTED status can be submitted."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ev_count = claim.evidences.count()
        if ev_count < 1:
            return Response(
                {"error": "A claim cannot be submitted without at least one piece of evidence attached."}, 
                status=status.HTTP_409_CONFLICT
            )
        
        old_status = claim.status
        new_status = ClaimStatus.SUBMITTED if old_status == ClaimStatus.DRAFT else ClaimStatus.RESUBMITTED
        
        with transaction.atomic():
            claim.status = new_status
            claim.save()
            
            ClaimStatusHistory.objects.create(
                claim=claim,
                old_status=old_status,
                new_status=new_status,
                changed_by=request.app_user
            )
            
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="CLAIM_SUBMITTED",
                old_value={"status": old_status},
                new_value={"status": new_status}
            )
            
        return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

class EvidenceView(APIView):
    permission_classes = [IsAnyRole]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request, id):
        claim = get_object_or_404(Claim, id=id)
        if request.app_user.role == UserRole.EMPLOYEE and claim.employee != request.app_user:
            return Response({"error": "You do not have permission to view this evidence."}, status=status.HTTP_403_FORBIDDEN)
        
        evidences = Evidence.objects.filter(claim_id=id)
        serializer = EvidenceSerializer(evidences, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, id):
        if request.app_user.role != UserRole.EMPLOYEE:
            return Response({"error": "Only employees can upload evidence."}, status=status.HTTP_403_FORBIDDEN)
            
        claim = get_object_or_404(Claim, id=id, employee=request.app_user)
        if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
            return Response(
                {"error": "Evidence can only be uploaded in DRAFT or CHANGES_REQUESTED state."}, 
                status=status.HTTP_409_CONFLICT
            )
        
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            evidence = Evidence(
                claim=claim,
                file=file_obj,
                mime_type=file_obj.content_type or "application/octet-stream",
                uploaded_by=request.app_user
            )
            evidence.save()
            
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="EVIDENCE_ATTACHED",
                new_value={
                    "evidence_id": str(evidence.id), 
                    "file_name": evidence.file_name, 
                    "content_hash": evidence.content_hash
                }
            )
            
        return Response(EvidenceSerializer(evidence).data, status=status.HTTP_201_CREATED)

class EvidenceDetailView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request, id, evidence_id):
        claim = get_object_or_404(Claim, id=id)
        if request.app_user.role == UserRole.EMPLOYEE and claim.employee != request.app_user:
            return Response({"error": "You do not have permission to access this evidence."}, status=status.HTTP_403_FORBIDDEN)
        
        evidence = get_object_or_404(Evidence, id=evidence_id, claim=claim)
        return FileResponse(evidence.file, content_type=evidence.mime_type)

class EvidenceDeleteView(APIView):
    permission_classes = [IsEmployee]

    def delete(self, request, id, evidence_id):
        claim = get_object_or_404(Claim, id=id, employee=request.app_user)
        if claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
            return Response(
                {"error": "Evidence can only be deleted in DRAFT or CHANGES_REQUESTED state."}, 
                status=status.HTTP_409_CONFLICT
            )
        
        evidence = get_object_or_404(Evidence, id=evidence_id, claim=claim)
        
        with transaction.atomic():
            ev_id = str(evidence.id)
            ev_name = evidence.file_name
            evidence.delete()
            
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="EVIDENCE_REMOVED",
                old_value={"evidence_id": ev_id, "file_name": ev_name}
            )
            
        return Response({"message": "Evidence removed successfully."}, status=status.HTTP_200_OK)

# Reviewer Views
class CheckEvidenceReuseView(APIView):
    permission_classes = [IsReviewer]

    def get(self, request, id):
        evidence = get_object_or_404(Evidence, id=id)
        duplicates = Evidence.objects.filter(content_hash=evidence.content_hash).exclude(claim=evidence.claim)
        reused_claim_ids = list(duplicates.values_list('claim_id', flat=True))
        
        return Response({
            "primary_claim": str(evidence.claim_id),
            "other_claims": [str(cid) for cid in reused_claim_ids],
            "flagged": len(reused_claim_ids) > 0,
            "content_hash": evidence.content_hash
        }, status=status.HTTP_200_OK)

class FlagEvidenceReuseView(APIView):
    permission_classes = [IsReviewer]

    def post(self, request):
        serializer = EvidenceFlagSerializer(data=request.data)
        if serializer.is_valid():
            with transaction.atomic():
                flag = serializer.save(flagged_by=request.app_user)
                AuditLog.objects.create(
                    claim=flag.primary_claim,
                    actor=request.app_user,
                    action="EVIDENCE_FLAGGED",
                    new_value={
                        "flag_id": str(flag.id), 
                        "evidence_id": str(flag.evidence.id), 
                        "reviewer_notes": flag.reviewer_notes
                    }
                )
                return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ReviewerClaimsListView(generics.ListAPIView):
    permission_classes = [IsReviewer]
    serializer_class = ClaimSerializer

    def get_queryset(self):
        return Claim.objects.filter(status__in=[ClaimStatus.SUBMITTED, ClaimStatus.RESUBMITTED])

class ReviewClaimDecisionView(APIView):
    permission_classes = [IsReviewer]

    def post(self, request, id):
        claim = get_object_or_404(Claim, id=id)
        if claim.status not in [ClaimStatus.SUBMITTED, ClaimStatus.RESUBMITTED]:
            return Response(
                {"error": "Reviewer can only review SUBMITTED or RESUBMITTED claims."}, 
                status=status.HTTP_409_CONFLICT
            )
        
        decision = request.data.get('decision')
        remarks = request.data.get('remarks', '')
        
        if decision not in [ClaimStatus.APPROVED, ClaimStatus.CHANGES_REQUESTED, ClaimStatus.REJECTED]:
            return Response({"error": "Invalid review decision."}, status=status.HTTP_400_BAD_REQUEST)
        
        if decision == ClaimStatus.APPROVED:
            if claim.evidences.count() < 1:
                return Response(
                    {"error": "Claim requires at least 1 file to be approved."}, 
                    status=status.HTTP_409_CONFLICT
                )
            if claim.amount > 100 and claim.evidences.count() < 1:
                return Response(
                    {"error": "Expense claims exceeding $100 require formal invoice evidence for approval."}, 
                    status=status.HTTP_409_CONFLICT
                )

        old_status = claim.status
        with transaction.atomic():
            claim.status = decision
            claim.save()
            
            ClaimStatusHistory.objects.create(
                claim=claim,
                old_status=old_status,
                new_status=decision,
                changed_by=request.app_user,
                reason=remarks
            )
            
            if remarks:
                ReviewerComment.objects.create(
                    claim=claim,
                    reviewer=request.app_user,
                    comment_text=remarks
                )
                
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="CLAIM_REVIEWED",
                old_value={"status": old_status},
                new_value={
                    "status": decision, 
                    "remarks": remarks, 
                    "sufficiency_assessment": "Verified"
                }
            )
            
        return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

class AddReviewerCommentView(APIView):
    permission_classes = [IsReviewer]

    def post(self, request, id):
        claim = get_object_or_404(Claim, id=id)
        comment_text = request.data.get('comment')
        if not comment_text:
            return Response({"error": "Comment text is required."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            comment = ReviewerComment.objects.create(
                claim=claim,
                reviewer=request.app_user,
                comment_text=comment_text
            )
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="COMMENT_ADDED",
                new_value={"comment": comment_text}
            )
            
        return Response(ReviewerCommentSerializer(comment).data, status=status.HTTP_201_CREATED)

class ClaimsHistoryView(generics.ListAPIView):
    permission_classes = [IsAnyRole]
    serializer_class = ClaimStatusHistorySerializer

    def get_queryset(self):
        return ClaimStatusHistory.objects.filter(claim_id=self.kwargs.get('id')).order_by('changed_at')

# Controller Views
class ControllerClaimsListView(generics.ListAPIView):
    permission_classes = [IsController]
    serializer_class = ClaimSerializer
    queryset = Claim.objects.all()

class FinalizeClaimView(APIView):
    permission_classes = [IsController]

    def post(self, request, id):
        claim = get_object_or_404(Claim, id=id)
        if claim.status != ClaimStatus.APPROVED:
            return Response({"error": "Only APPROVED claims can be finalized."}, status=status.HTTP_409_CONFLICT)
        
        old_status = claim.status
        with transaction.atomic():
            claim.status = ClaimStatus.FINALIZED
            claim.finalized_at = timezone.now()
            claim.save()
            
            ClaimStatusHistory.objects.create(
                claim=claim,
                old_status=old_status,
                new_status=ClaimStatus.FINALIZED,
                changed_by=request.app_user,
                reason="Finalized by Controller"
            )
            
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="CLAIM_FINALIZED",
                old_value={"status": old_status},
                new_value={
                    "status": ClaimStatus.FINALIZED, 
                    "finalized_at": str(claim.finalized_at)
                }
            )
            
        return Response(ClaimSerializer(claim).data, status=status.HTTP_200_OK)

class AdjustClaimView(APIView):
    permission_classes = [IsController]

    def post(self, request, id):
        claim = get_object_or_404(Claim, id=id)
        if claim.status != ClaimStatus.FINALIZED:
            return Response({"error": "Only FINALIZED claims can be adjusted."}, status=status.HTTP_409_CONFLICT)
        
        new_amount = request.data.get('amount')
        reason = request.data.get('reason')
        
        if not new_amount or not reason:
            return Response({"error": "Amount and reason are required."}, status=status.HTTP_400_BAD_REQUEST)
        
        old_amount = claim.amount
        with transaction.atomic():
            claim.amount = new_amount
            claim.save()
            
            adjustment = PostFinalizationAdjustment.objects.create(
                claim=claim,
                original_claim_amount=old_amount,
                adjusted_amount=new_amount,
                controller=request.app_user,
                reason=reason
            )
            
            AuditLog.objects.create(
                claim=claim,
                actor=request.app_user,
                action="CLAIM_ADJUSTED",
                old_value={"amount": float(old_amount)},
                new_value={"amount": float(new_amount), "reason": reason}
            )
            
        return Response(PostFinalizationAdjustmentSerializer(adjustment).data, status=status.HTTP_200_OK)

class ClaimAuditLogView(generics.ListAPIView):
    permission_classes = [IsAnyRole]
    serializer_class = AuditLogSerializer

    def get_queryset(self):
        return AuditLog.objects.filter(claim_id=self.kwargs.get('id')).order_by('timestamp')