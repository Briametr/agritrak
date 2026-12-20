from django.contrib import admin
from .models import FarmSection, UserProfile, Worker, Attendance, Commodity, Sale, FarmPlan, FarmPhoto, NotificationCampaign, NotificationDelivery
admin.site.register([FarmSection, UserProfile, Worker, Attendance, Commodity, Sale, FarmPlan, FarmPhoto, NotificationCampaign, NotificationDelivery])
