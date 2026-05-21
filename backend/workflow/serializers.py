from rest_framework import serializers
from workflow.models import User, Claim, ClaimStatusHistory, ReviewerComment, AuditLog, Evidence, EvidenceFlag, PostFinalizationAdjustment

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'

class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = ['id', 'claim', 'file_name', 'file_size', 'content_hash', 'mime_type', 'uploaded_by', 'uploaded_at']
        read_only_fields = ['file_name', 'file_size', 'content_hash', 'mime_type', 'uploaded_by']

class EvidenceFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvidenceFlag
        fields = '__all__'

class ReviewerCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewerComment
        fields = '__all__'
        read_only_fields = ['reviewer']

class ClaimStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.name', read_only=True)
    class Meta:
        model = ClaimStatusHistory
        fields = ['id', 'old_status', 'new_status', 'changed_by', 'changed_by_name', 'changed_at', 'reason']

class ClaimSerializer(serializers.ModelSerializer):
    evidences = EvidenceSerializer(many=True, read_only=True)
    reviewer_comments = ReviewerCommentSerializer(many=True, read_only=True)
    status_histories = ClaimStatusHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Claim
        fields = ['id', 'employee', 'status', 'amount', 'description', 'purpose', 'created_at', 'updated_at', 'finalized_at', 'version', 'evidences', 'reviewer_comments', 'status_histories']
        read_only_fields = ['employee', 'status', 'version', 'created_at', 'updated_at', 'finalized_at']

class AuditLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.name', read_only=True)
    class Meta:
        model = AuditLog
        fields = ['id', 'claim', 'actor', 'actor_name', 'timestamp', 'action', 'old_value', 'new_value', 'metadata']

class PostFinalizationAdjustmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostFinalizationAdjustment
        fields = '__all__'
        read_only_fields = ['original_claim_amount', 'controller']