from django.urls import path
from . import views

app_name = 'nucleo'

urlpatterns = [
    # Páginas públicas
    path('', views.LandingView.as_view(), name='landing'),
    path('registro/', views.RegistroClienteView.as_view(), name='registro_cliente'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    
    # Dashboard cliente (después del login)
    path('dashboard/', views.DashboardClienteView.as_view(), name='dashboard_cliente'),
    
    # Gestión de negocios
    path('crear-negocio/', views.CrearNegocioView.as_view(), name='crear_negocio'),
    path('ajax/crear-negocio/', views.CrearNegocioAjaxView.as_view(), name='crear_negocio_ajax'),
    
    # Perfil del cliente
    path('perfil/', views.PerfilClienteView.as_view(), name='perfil_cliente'),
    
    # Dashboard de negocio específico
    path('negocio/<uuid:negocio_id>/', views.DashboardNegocioView.as_view(), name='dashboard_negocio'),
]