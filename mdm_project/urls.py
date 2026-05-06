from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from mdm_core.views import (
    HealthCheckViewSet,
    SourceCustomerRecordViewSet,
    DuplicateCandidateViewSet,
    MergeRequestViewSet,
    MasterCustomerViewSet,
    AuditLogViewSet,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/health/", HealthCheckViewSet.as_view({"get": "list"}), name="health"),
    path("api/source-customers/", SourceCustomerRecordViewSet.as_view({"get": "list", "post": "create"}), name="source-customer-list"),
    path("api/duplicate-candidates/", DuplicateCandidateViewSet.as_view({"get": "list"}), name="duplicate-candidate-list"),
    path("api/duplicate-candidates/<int:pk>/", DuplicateCandidateViewSet.as_view({"get": "retrieve"}), name="duplicate-candidate-detail"),
    path("api/duplicate-candidates/detect/", DuplicateCandidateViewSet.as_view({"post": "detect"}), name="duplicate-candidate-detect"),
    path("api/merge-requests/create/", MergeRequestViewSet.as_view({"post": "create_request"}), name="merge-request-create"),
    path("api/merge-requests/<int:pk>/review/", MergeRequestViewSet.as_view({"post": "review"}), name="merge-request-review"),
    path("api/merge-requests/<int:pk>/execute/", MergeRequestViewSet.as_view({"post": "execute"}), name="merge-request-execute"),
    path("api/master-customers/", MasterCustomerViewSet.as_view({"get": "list"}), name="master-customer-list"),
    path("api/master-customers/<int:pk>/", MasterCustomerViewSet.as_view({"get": "retrieve"}), name="master-customer-detail"),
    path("api/audit-logs/", AuditLogViewSet.as_view({"get": "list"}), name="audit-log-list"),
]
