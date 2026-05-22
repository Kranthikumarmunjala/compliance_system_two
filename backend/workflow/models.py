import uuid
import hashlib
from django.db import models
from django.core.exceptions import ValidationError

class UserRole(models.TextChoices):
    EMPLOYEE = 'EMPLOYEE', 'Employee'
    REVIEWER = 'REVIEWER', 'Finance Reviewer'
    CONTROLLER = 'CONTROLLER', 'Finance Controller'

class User(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.EMPLOYEE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.role})"

class ClaimStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    SUBMITTED = 'SUBMITTED', 'Submitted'
    CHANGES_REQUESTED = 'CHANGES_REQUESTED', 'Changes Requested'
    RESUBMITTED = 'RESUBMITTED', 'Resubmitted'
    APPROVED = 'APPROVED', 'Approved'
    FINALIZED = 'FINALIZED', 'Finalized'
    REJECTED = 'REJECTED', 'Rejected'


class Claim(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey(User, on_delete=models.PROTECT, related_name='claims')
    status = models.CharField(max_length=20, choices=ClaimStatus.choices, default=ClaimStatus.DRAFT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    purpose = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    finalized_at = models.DateTimeField(null=True, blank=True)
    
    # Optimistic locking version
    version = models.IntegerField(default=1)

    def save(self, *args, **kwargs):
        # Use _state.adding to check if this is an update rather than a new record creation
        if not self._state.adding:
            original = Claim.objects.get(pk=self.pk)
            if original.version != self.version:
                raise ValidationError("Concurrency conflict: This record has been updated by another process. Please refresh.")
            self.version += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Claim {self.id} - {self.status} (${self.amount})"

# class Claim(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     employee = models.ForeignKey(User, on_delete=models.PROTECT, related_name='claims')
#     status = models.CharField(max_length=20, choices=ClaimStatus.choices, default=ClaimStatus.DRAFT)
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     description = models.TextField()
#     purpose = models.CharField(max_length=255)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     finalized_at = models.DateTimeField(null=True, blank=True)
    
#     # Optimistic locking version
#     version = models.IntegerField(default=1)

#     def save(self, *args, **kwargs):
#         if self.pk:
#             original = Claim.objects.get(pk=self.pk)
#             if original.version != self.version:
#                 raise ValidationError("Concurrency conflict: This record has been updated by another process. Please refresh.")
#             self.version += 1
#         super().save(*args, **kwargs)

#     def __str__(self):
#         return f"Claim {self.id} - {self.status} (${self.amount})"

class ClaimStatusHistory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='status_histories')
    old_status = models.CharField(max_length=20, choices=ClaimStatus.choices, null=True, blank=True)
    new_status = models.CharField(max_length=20, choices=ClaimStatus.choices)
    changed_by = models.ForeignKey(User, on_delete=models.PROTECT)
    changed_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(null=True, blank=True)

# class ReviewerComment(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='reviewer_comments')
#     reviewer = models.ForeignKey(User, on_delete=models.PROTECT)
#     comment_text = models.TextField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     def save(self, *args, **kwargs):
#         if self.pk:
#             raise ValidationError("Compliance Violation: Reviewer commentary is immutable once saved.")
#         super().save(*args, **kwargs)

#     def delete(self, *args, **kwargs):
#         raise ValidationError("Compliance Violation: Reviewer commentary is immutable once saved.")



class ReviewerComment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='reviewer_comments')
    reviewer = models.ForeignKey(User, on_delete=models.PROTECT)
    comment_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Block edits on existing comment records
        if not self._state.adding:
            raise ValidationError("Compliance Violation: Reviewer commentary is immutable once saved.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Compliance Violation: Reviewer commentary is immutable once saved.")
    
    
class PostFinalizationAdjustment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='adjustments')
    original_claim_amount = models.DecimalField(max_digits=10, decimal_places=2)
    adjusted_amount = models.DecimalField(max_digits=10, decimal_places=2)
    controller = models.ForeignKey(User, on_delete=models.PROTECT)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

# class AuditLog(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     claim = models.ForeignKey(Claim, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
#     actor = models.ForeignKey(User, on_delete=models.PROTECT)
#     timestamp = models.DateTimeField(auto_now_add=True)
#     action = models.CharField(max_length=100)
#     old_value = models.JSONField(null=True, blank=True)
#     new_value = models.JSONField(null=True, blank=True)
#     metadata = models.JSONField(null=True, blank=True)

#     def save(self, *args, **kwargs):
#         if self.pk:
#             raise ValidationError("Compliance Violation: Audit records are append-only.")
#         super().save(*args, **kwargs)

#     def delete(self, *args, **kwargs):
#         raise ValidationError("Compliance Violation: Audit records cannot be deleted.")


class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    timestamp = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=100)
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    def save(self, *args, **kwargs):
        # Block edits on existing audit records
        if not self._state.adding:
            raise ValidationError("Compliance Violation: Audit records are append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Compliance Violation: Audit records cannot be deleted.")

# class Evidence(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='evidences')
#     file = models.FileField(upload_to='evidence_uploads/')
#     file_name = models.TextField()
#     file_size = models.IntegerField(default=0)
#     content_hash = models.CharField(max_length=64, blank=True)  # SHA-256
#     mime_type = models.CharField(max_length=100)
#     uploaded_by = models.ForeignKey(User, on_delete=models.PROTECT)
#     uploaded_at = models.DateTimeField(auto_now_add=True)

#     def save(self, *args, **kwargs):
#         if self.pk:
#             raise ValidationError("Compliance Violation: Saved evidence files are immutable.")
        
#         if not self.content_hash and self.file:
#             hasher = hashlib.sha256()
#             for chunk in self.file.chunks():
#                 hasher.update(chunk)
#             self.content_hash = hasher.hexdigest()
#             self.file_size = self.file.size
#             self.file_name = self.file.name

#         super().save(*args, **kwargs)

#     def delete(self, *args, **kwargs):
#         if self.claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
#             raise ValidationError("Compliance Violation: Evidence cannot be removed after submission.")
#         super().delete(*args, **kwargs)



class Evidence(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='evidences')
    file = models.FileField(upload_to='evidence_uploads/')
    file_name = models.TextField()
    file_size = models.IntegerField(default=0)
    content_hash = models.CharField(max_length=64, blank=True)  # SHA-256
    mime_type = models.CharField(max_length=100)
    uploaded_by = models.ForeignKey(User, on_delete=models.PROTECT)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Block edits on existing evidence records
        if not self._state.adding:
            raise ValidationError("Compliance Violation: Saved evidence files are immutable.")
        
        if not self.content_hash and self.file:
            hasher = hashlib.sha256()
            for chunk in self.file.chunks():
                hasher.update(chunk)
            self.content_hash = hasher.hexdigest()
            self.file_size = self.file.size
            self.file_name = self.file.name

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.claim.status not in [ClaimStatus.DRAFT, ClaimStatus.CHANGES_REQUESTED]:
            raise ValidationError("Compliance Violation: Evidence cannot be removed after submission.")
        super().delete(*args, **kwargs)

class EvidenceFlag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evidence = models.ForeignKey(Evidence, on_delete=models.CASCADE, related_name='flags')
    primary_claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='primary_flags')
    secondary_claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='secondary_flags')
    flagged_by = models.ForeignKey(User, on_delete=models.PROTECT)
    flagged_at = models.DateTimeField(auto_now_add=True)
    reviewer_notes = models.TextField(null=True, blank=True)
    resolved = models.BooleanField(default=False)
    resolution_notes = models.TextField(null=True, blank=True)