from django.urls import path
from . import views

app_name = 'vehiculos'

urlpatterns = [
    # URL de la Vista Portero para Documentos del Vehículo
    path('documento-seguro/<int:documento_id>/', views.documento_seguro, name='documento_seguro'),

    # URL de la Vista Portero para Comprobantes de Gastos
    path('comprobante-seguro/<int:gasto_id>/', views.comprobante_seguro, name='comprobante_seguro'), 

    # 🌟 CRÍTICO: NUEVA URL para Documentos del Cliente (DNI, Recibos de Sueldo)
    path('documento-cliente-seguro/<int:documento_cliente_id>/', views.documento_cliente_seguro, name='documento_cliente_seguro'),
]