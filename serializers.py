from rest_framework import serializers
from .models import FarmSection, Worker, Attendance, Commodity, Sale, FarmPlan, FarmPhoto

class FarmSectionSerializer(serializers.ModelSerializer):
    class Meta: model = FarmSection; fields = "__all__"
class WorkerSerializer(serializers.ModelSerializer):
    section_name = serializers.CharField(source="section.name", read_only=True)
    class Meta: model = Worker; fields = "__all__"
class AttendanceSerializer(serializers.ModelSerializer):
    payable_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta: model = Attendance; fields = "__all__"; read_only_fields = ("recorded_by", "device_record_id", "updated_at")
    def validate(self, attrs):
        request = self.context["request"]
        if "overtime_amount" in attrs and attrs["overtime_amount"] and request.user.farm_profile.role not in ("ADMIN", "ACCOUNTS"):
            raise serializers.ValidationError("Only administrators or accounts officers may enter overtime.")
        return attrs
class CommoditySerializer(serializers.ModelSerializer):
    class Meta: model = Commodity; fields = "__all__"
class SaleSerializer(serializers.ModelSerializer):
    total = serializers.DecimalField(max_digits=16, decimal_places=2, read_only=True)
    class Meta: model = Sale; fields = "__all__"; read_only_fields = ("recorded_by", "device_record_id")
class FarmPlanSerializer(serializers.ModelSerializer):
    class Meta: model = FarmPlan; fields = "__all__"; read_only_fields = ("created_by",)


class FarmPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmPhoto
        fields = "__all__"
        read_only_fields = ("uploaded_by", "created_at")
