from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.views.generic import TemplateView
from backend.views import (
    UserProfileView,
    ProductViewSet,
    InventoryViewSet,
    SupplierViewSet,
    BranchViewSet,
    CustomUserViewSet,
    SaleViewSet,
    OrderViewSet,
    CompanyManagementView,
    ClientAccountsView,
    BillingPlansView,
    SubscriptionViewSet,
    StockReportView,
    SalesReportView,
    SubscriptionMyCompanyView,
    CartAddView,
    CartView,
    CartCheckoutView,
    PurchaseViewSet,
)
# Crear el router para las vistas de la API
from rest_framework.routers import DefaultRouter

# Crear un enrutador para las vistas de la API
router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'inventory', InventoryViewSet)
router.register(r'suppliers', SupplierViewSet)
router.register(r'branches', BranchViewSet)
router.register(r'users', CustomUserViewSet)
router.register(r'sales', SaleViewSet)  # Endpoints de Ventas
router.register(r'orders', OrderViewSet)  # Endpoints de Ã“rdenes
router.register(r'subscriptions', SubscriptionViewSet)  # Endpoints de suscripciones
router.register(r'purchases', PurchaseViewSet)  # Compras / ingreso de stock

urlpatterns = [
    # Ruta para el panel de administraciÃ³n de Django
    path('admin/', admin.site.urls),

    # Rutas para la autenticaciÃ³n JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # SuscripciÃ³n propia (debe ir antes del include del router)
    path('api/subscriptions/me/', SubscriptionMyCompanyView.as_view(), name='subscription-me'),
    # Carrito
    path('api/cart/', CartView.as_view(), name='cart-view'),
    path('api/cart/add/', CartAddView.as_view(), name='cart-add'),
    path('api/cart/checkout/', CartCheckoutView.as_view(), name='cart-checkout'),

    # Incluir las rutas de la API desde el enrutador
    path('api/', include(router.urls)),  # AquÃ­ se incluyen los endpoints de la API
    # Ruta para el perfil de usuario (agregar aquÃ­)
    path('api/profile/', UserProfileView.as_view(), name='user-profile'),
    # Endpoints administrativos (super_admin)
    path('api/admin/companies/', CompanyManagementView.as_view(), name='admin-companies'),
    path('api/admin/companies/<int:pk>/', CompanyManagementView.as_view(), name='admin-companies-detail'),
    path('api/admin/accounts/', ClientAccountsView.as_view(), name='admin-client-accounts'),
    path('api/admin/accounts/<int:pk>/', ClientAccountsView.as_view(), name='admin-client-accounts-detail'),
    path('api/admin/billing/', BillingPlansView.as_view(), name='admin-billing'),
    path('api/reports/stock/', StockReportView.as_view(), name='report-stock'),
    path('api/reports/sales/', SalesReportView.as_view(), name='report-sales'),
    path('api/subscriptions/me/', SubscriptionMyCompanyView.as_view(), name='subscription-me'),
    # Ruta para los templates frontend (sirve directamente las pÃ¡ginas HTML)
    path('', TemplateView.as_view(template_name='index.html'), name='index'),  # PÃ¡gina principal
    path('login/', TemplateView.as_view(template_name='login.html'), name='login'),  # PÃ¡gina de login
    path('dashboard/', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),  # PÃ¡gina de dashboard
    path('catalog/', TemplateView.as_view(template_name='catalog.html'), name='catalog'),  # PÃ¡gina del catÃ¡logo
    path('checkout/', TemplateView.as_view(template_name='checkout.html'), name='checkout'),  # PÃ¡gina de checkout
    path('product_detail/', TemplateView.as_view(template_name='product_detail.html'), name='product_detail'),  # PÃ¡gina de detalle del producto
]

