from django.contrib import admin
from django.urls import path ,include
from rest_framework_simplejwt.views import TokenRefreshView , TokenObtainPairView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView


urlpatterns = [
    path("admin/", admin.site.urls),
    path('', include('api.urls')),
    # Indexing
    path('silk/', include('silk.urls', namespace='silk')),
     # JWT Token
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
     # YOUR PATTERNS
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Optional UI
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    #djoer endpoints with jwt
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.jwt")),

    
]
