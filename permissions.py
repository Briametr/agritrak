from rest_framework.permissions import BasePermission, SAFE_METHODS

class FarmRolePermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and hasattr(request.user, "farm_profile"))

    def has_object_permission(self, request, view, obj):
        profile = request.user.farm_profile
        if profile.role == "ADMIN": return True
        section = getattr(obj, "section", None)
        if section is None and hasattr(obj, "worker"): section = obj.worker.section
        if section is not None and not profile.sections.filter(pk=section.pk).exists(): return False
        if view.basename in ("commodity",) and profile.role not in ("ADMIN", "SALES"): return request.method in SAFE_METHODS
        if view.basename in ("attendance", "worker") and profile.role == "SALES": return False
        if view.basename == "sale" and profile.role not in ("ADMIN", "SALES"): return False
        if view.basename == "farmplan" and profile.role == "SALES": return False
        return True
