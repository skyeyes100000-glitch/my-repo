from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter


urlpatterns = [
    path('products/', views.ProductListCreateApiView.as_view()),
    path('products/<int:pk>', views.ProductDetailApiView.as_view(), name='product-detail'),
    path('products/info/', views.ProductInfoApiView.as_view()),
    path('users',views.UserListAPIView.as_view())
]

router = DefaultRouter()
router.register('orders', views.OrderViewSet, basename= 'order')
urlpatterns += router.urls



# Nested Routers (Advanced)
# router = routers.DefaultRouter()
# router.register(r'categories', CategoryViewSet, basename='category')

# category_router = routers.NestedDefaultRouter(router, r'categories', lookup='category')
# category_router.register(r'products', ProductViewSet, basename='category-products')

# urlpatterns = [
#     path('', include(router.urls)),
#     path('', include(category_router.urls)),]


