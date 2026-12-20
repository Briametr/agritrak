from rest_framework import viewsets, permissions, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import IntegrityError, transaction
from .models import FarmSection, Worker, Attendance, Commodity, Sale, FarmPlan, FarmPhoto, NotificationCampaign, NotificationDelivery
from .serializers import (FarmSectionSerializer, WorkerSerializer, AttendanceSerializer,
                          CommoditySerializer, SaleSerializer, FarmPlanSerializer, FarmPhotoSerializer)
from .permissions import FarmRolePermission

class ScopedViewSet(viewsets.ModelViewSet):
    permission_classes = [FarmRolePermission]
    def scoped(self, qs):
        profile = self.request.user.farm_profile
        if profile.role == "ADMIN": return qs
        if hasattr(self, "section_lookup"):
            return qs.filter(**{self.section_lookup + "__in": profile.sections.all()})
        return qs
    def perform_create(self, serializer): serializer.save()

class SectionViewSet(ScopedViewSet):
    queryset = FarmSection.objects.all()
    serializer_class = FarmSectionSerializer
    def get_queryset(self):
        p = self.request.user.farm_profile
        return self.queryset if p.role == "ADMIN" else self.queryset.filter(pk__in=p.sections.all())

class WorkerViewSet(ScopedViewSet):
    queryset = Worker.objects.select_related("section").all()
    serializer_class = WorkerSerializer
    section_lookup = "section"
    def get_queryset(self):
        qs = self.queryset
        p = self.request.user.farm_profile
        return qs if p.role == "ADMIN" else qs.filter(section__in=p.sections.all())

class AttendanceViewSet(ScopedViewSet):
    queryset = Attendance.objects.select_related("worker", "worker__section").all()
    serializer_class = AttendanceSerializer
    section_lookup = "worker__section"
    def get_queryset(self):
        p = self.request.user.farm_profile
        return self.queryset if p.role == "ADMIN" else self.queryset.filter(worker__section__in=p.sections.all())
    def perform_create(self, serializer): serializer.save(recorded_by=self.request.user)

class CommodityViewSet(ScopedViewSet):
    queryset = Commodity.objects.all()
    serializer_class = CommoditySerializer
    def get_queryset(self): return self.queryset

class SaleViewSet(ScopedViewSet):
    queryset = Sale.objects.select_related("section", "commodity").all()
    serializer_class = SaleSerializer
    def get_queryset(self):
        p = self.request.user.farm_profile
        return self.queryset if p.role == "ADMIN" else self.queryset.filter(section__in=p.sections.all())
    def perform_create(self, serializer): serializer.save(recorded_by=self.request.user)

class FarmPlanViewSet(ScopedViewSet):
    queryset = FarmPlan.objects.select_related("section").all()
    serializer_class = FarmPlanSerializer
    def get_queryset(self):
        p = self.request.user.farm_profile
        return self.queryset if p.role == "ADMIN" else self.queryset.filter(section__in=p.sections.all())
    def perform_create(self, serializer): serializer.save(created_by=self.request.user)

class SyncViewSet(viewsets.ViewSet):
    permission_classes = [FarmRolePermission]
    @action(detail=False, methods=["post"])
    def push(self, request):
        results = []
        for item in request.data.get("operations", []):
            kind = item.get("type")
            data = item.get("data", {})
            try:
                with transaction.atomic():
                    if kind == "attendance":
                        serializer = AttendanceSerializer(data=data, context={"request": request})
                        serializer.is_valid(raise_exception=True)
                        serializer.save(recorded_by=request.user)
                    elif kind == "sale":
                        serializer = SaleSerializer(data=data, context={"request": request})
                        serializer.is_valid(raise_exception=True)
                        serializer.save(recorded_by=request.user)
                    else:
                        raise ValueError("Unsupported sync operation type")
                results.append({"client_id": item.get("client_id"), "status": "accepted"})
            except IntegrityError:
                results.append({"client_id": item.get("client_id"), "status": "duplicate"})
            except Exception as exc:
                results.append({"client_id": item.get("client_id"), "status": "rejected", "message": str(exc)})
        return Response({"results": results}, status=status.HTTP_200_OK)


class FarmPhotoViewSet(ScopedViewSet):
    queryset = FarmPhoto.objects.select_related("section", "uploaded_by").all()
    serializer_class = FarmPhotoSerializer

    def get_queryset(self):
        profile = self.request.user.farm_profile
        if profile.role == "ADMIN":
            return self.queryset
        return self.queryset.filter(section__in=profile.sections.all())

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


from datetime import date
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .ai_services import build_farm_report, planning_recommendations

class AIReportView(APIView):
    permission_classes = [FarmRolePermission]

    def get(self, request):
        try:
            start = date.fromisoformat(request.query_params["start"]) if request.query_params.get("start") else None
            end = date.fromisoformat(request.query_params["end"]) if request.query_params.get("end") else None
        except ValueError:
            return Response({"detail": "Use ISO dates YYYY-MM-DD for start and end."}, status=400)
        return Response(build_farm_report(request.user, start, end))

class PlanningAdviceView(APIView):
    permission_classes = [FarmRolePermission]

    def get(self, request):
        return Response(planning_recommendations(request.user))


class NotificationCampaignViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """Admin-only bulk notification creation and delivery history."""
    permission_classes = [FarmRolePermission]

    def get_queryset(self):
        if self.request.user.farm_profile.role != "ADMIN":
            return NotificationCampaign.objects.none()
        return NotificationCampaign.objects.prefetch_related("deliveries__worker").order_by("-created_at")

    def create(self, request):
        if request.user.farm_profile.role != "ADMIN":
            return Response({"detail": "Only administrators can send bulk notifications."}, status=403)
        channel = str(request.data.get("channel", "")).upper()
        message = str(request.data.get("message", "")).strip()
        if channel not in ("SMS", "WHATSAPP"):
            return Response({"detail": "channel must be SMS or WHATSAPP."}, status=400)
        if not message or len(message) > 1600:
            return Response({"detail": "Enter a message of 1–1600 characters."}, status=400)
        worker_ids = request.data.get("worker_ids") or []
        section_ids = request.data.get("section_ids") or []
        if not isinstance(worker_ids, list) or not isinstance(section_ids, list):
            return Response({"detail": "worker_ids and section_ids must be lists."}, status=400)
        workers = Worker.objects.filter(active=True)
        if worker_ids:
            workers = workers.filter(pk__in=worker_ids)
        elif section_ids:
            workers = workers.filter(section_id__in=section_ids)
        consent_field = "sms_opt_in" if channel == "SMS" else "whatsapp_opt_in"
        workers = workers.filter(**{consent_field: True}).exclude(phone="").distinct()
        campaign = NotificationCampaign.objects.create(created_by=request.user, message=message, channel=channel)
        from .notifications import send_sms, send_whatsapp
        sender = send_sms if channel == "SMS" else send_whatsapp
        for worker in workers:
            delivery = NotificationDelivery.objects.create(campaign=campaign, worker=worker, destination=worker.phone)
            try:
                provider_id = sender(worker.phone, message)
                delivery.status = "SENT"
                delivery.provider_message_id = provider_id
                from django.utils import timezone
                delivery.sent_at = timezone.now()
            except Exception as exc:
                delivery.status = "FAILED"
                delivery.error_message = str(exc)[:500]
            delivery.save()
        campaign.recipient_count = campaign.deliveries.count()
        campaign.save(update_fields=["recipient_count"])
        return Response({"campaign_id": campaign.pk, "channel": channel, "recipient_count": campaign.recipient_count,
                         "sent": campaign.deliveries.filter(status="SENT").count(),
                         "failed": campaign.deliveries.filter(status="FAILED").count(),
                         "detail": "Only workers with recorded channel consent were included."}, status=201)

    def retrieve(self, request, *args, **kwargs):
        campaign = self.get_object()
        return Response({"id": campaign.pk, "channel": campaign.channel, "message": campaign.message,
                         "created_at": campaign.created_at, "recipient_count": campaign.recipient_count,
                         "deliveries": list(campaign.deliveries.values("worker__name", "destination", "status", "error_message", "sent_at"))})
