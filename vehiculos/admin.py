# ======================================================================================
# Archivo: vehiculos/admin.py - VERSIÓN FINAL Y CONSISTENTE
# Todas las funciones se revisaron y corrigieron para eliminar errores de sintaxis y lógica.
# ======================================================================================
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from django.utils.html import format_html
from django.urls import reverse 
from django.db import models 
from django.forms import Textarea 
from django.contrib import messages 
from django.http import HttpResponseRedirect 
from django.core.exceptions import PermissionDenied

# Importaciones de Modelos (asumimos que todos están en .models)
from .models import Vehiculo, Gasto, Tramite, Documento, Venta, User, ChequeoItem, Comprador, Cuota, DocumentoCliente 
from django.contrib.auth.models import Group 
from django.utils.translation import gettext_lazy as _ 


# --- 1. Definición de Inlines ---

class GastoInline(admin.TabularInline):
    """Muestra los gastos y permite adjuntar el comprobante."""
    model = Gasto
    extra = 1
    fields = ('tipo_gasto', 'monto', 'descripcion', 'comprobante', 'ver_comprobante')
    readonly_fields = ('fecha_gasto', 'ver_comprobante') 
    classes = ['collapse', 'aligned'] 
    formfield_overrides = {models.TextField: {'widget': Textarea(attrs={'rows': 1, 'cols': 25})},}
    
    @admin.display(description='Ver Comprobante')
    def ver_comprobante(self, obj):
        if obj.pk: 
            if obj.comprobante:
                url = reverse('vehiculos:comprobante_seguro', args=[obj.pk]) 
                return format_html('<a href="{}" target="_blank">Ver Documento</a>', url)
            return "No tiene comprobante"
        return "Guardar para adjuntar/ver"


class TramiteInline(admin.TabularInline):
    """Muestra los trámites."""
    model = Tramite
    extra = 1
    fields = ('nombre', 'estado', 'es_obligatorio', 'fecha_completado', 'observaciones')
    formfield_overrides = {models.TextField: {'widget': Textarea(attrs={'rows': 1, 'cols': 25})},}
    

class DocumentoInline(admin.TabularInline):
    """Muestra los documentos subidos y el usuario que lo hizo, con visualizador seguro."""
    model = Documento
    extra = 1
    fields = ('tipo_documento', 'descripcion', 'archivo', 'ver_documento')
    readonly_fields = ('usuario_subida', 'fecha_subida', 'ver_documento',) 

    @admin.display(description='Visualizar Archivo')
    def ver_documento(self, obj):
        if obj.pk: 
            if obj.archivo:
                url = reverse('vehiculos:documento_seguro', args=[obj.pk])
                return format_html('<a href="{}" target="_blank">📄 VER DOCUMENTO</a>', url)
            return "No adjunto"
        return "Guardar para adjuntar/ver"

    def has_delete_permission(self, request, obj=None):
        is_admin = request.user.groups.filter(name='Administrador').exists()
        return request.user.is_superuser or is_admin
    
    def has_change_permission(self, request, obj=None):
        is_admin = request.user.groups.filter(name='Administrador').exists()
        return request.user.is_superuser or is_admin

# --- DOCUMENTOS DEL CLIENTE ---
class DocumentoClienteInline(admin.TabularInline):
    """Gestión de DNI, Recibos de Sueldo, Facturas de Servicio del cliente."""
    model = DocumentoCliente
    extra = 1
    fields = ('tipo_documento', 'descripcion', 'archivo', 'ver_documento_cliente')
    readonly_fields = ('usuario_subida', 'fecha_subida', 'ver_documento_cliente') 
    
    @admin.display(description='Visualizar Archivo')
    def ver_documento_cliente(self, obj):
        if obj.pk: 
            if obj.archivo:
                url = reverse('vehiculos:documento_cliente_seguro', args=[obj.pk])
                return format_html('<a href="{}" target="_blank">📄 VER DOCUMENTO</a>', url)
            return "No adjunto"
        return "Guardar para adjuntar/ver"

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.usuario_subida = request.user
        super().save_model(request, obj, form, change)


# --- CHECK-LIST DE RECEPCIÓN ---
class ChequeoItemInline(admin.StackedInline):
    """Permite gestionar el check-list de inventario físico y estado inicial."""
    model = ChequeoItem
    can_delete = False 
    max_num = 1 
    fields = (
        ('rueda_auxilio', 'gato_herramientas', 'manuales_llaves', 'matafuegos'),
        ('service_al_dia', 'verificacion_policial'),
        'observaciones_recepcion',
        ('usuario_completo', 'fecha_completado', 'is_completo_display')
    )
    readonly_fields = ('usuario_completo', 'fecha_completado', 'is_completo_display')

    @admin.display(description='Estado Físico Completo', boolean=True)
    def is_completo_display(self, obj):
        return obj.is_completo


# --- 2. Definición del Administrador del Vehículo (Modelo Padre) ---

class VehiculoAdmin(SimpleHistoryAdmin):
    """Configuración de la visualización y gestión del Vehículo."""
    
    list_display = (
        'matricula', 'marca', 'modelo', 'listo_para_transferir_display', 
        'estado_general', 'costo_total_adquisicion_display', 'ganancia_proyectada_display', 
    )
    list_filter = ('estado_general', 'fecha_adquisicion', 'marca')
    search_fields = ('matricula', 'vin', 'marca', 'modelo')
    
    fieldsets = (
        ('DATOS DE IDENTIFICACIÓN BÁSICOS', {'fields': ('vin', 'matricula', 'marca', 'modelo', 'anio', 'estado_general')}),
        ('DATOS DE TITULARIDAD Y REGISTRO (COPIAR DEL TÍTULO AUTOMOTOR)', {'fields': ('titular_nombre', 'titular_documento', 'titular_domicilio','uso','numero_motor','numero_chasis','registro_seccional', 'numero_titulo')}),
        ('CONTROL FINANCIERO', {'fields': ('precio_compra', 'precio_venta_estimado')}),
        ('ESTADO LEGAL', {'fields': ('listo_para_transferir_display',)}),
        ('ORIGEN', {'fields': ('origen_permuta',), 'description': 'Solo visible si el vehículo fue recibido como permuta.'}),
    )
    
    inlines = [ChequeoItemInline, GastoInline, TramiteInline, DocumentoInline]
    readonly_fields = ('listo_para_transferir_display', 'origen_permuta')
    
    @admin.display(description='Costo Total Adquisición', ordering='precio_compra')
    def costo_total_adquisicion_display(self, obj):
        return f"${obj.costo_total_adquisicion:,.2f}"

    @admin.display(description='Ganancia Proyectada', ordering='precio_venta_estimado')
    def ganancia_proyectada_display(self, obj):
        valor = obj.ganancia_proyectada
        color = 'green' if valor >= 0 else 'red'
        valor_formateado = f"${valor:,.2f}"
        return format_html('<strong style="color: {}">{}</strong>', color, valor_formateado)

    @admin.display(description='Estado Legal', boolean=True)
    def listo_para_transferir_display(self, obj):
        return obj.listo_para_transferir
        
    # ** FUNCIÓN CORREGIDA PARA PERMITIR ELIMINACIÓN DE ADMINISTRADORES **
    def has_delete_permission(self, request, obj=None):
        is_high_privilege = request.user.is_superuser or request.user.groups.filter(name='Administrador').exists()
        
        if obj:
            tiene_historial = obj.gastos.exists() or obj.documentos.exists() or Venta.objects.filter(vehiculo=obj).exists()
            
            # Si tiene historial, solo los de alto privilegio pueden eliminarlo.
            if tiene_historial:
                return is_high_privilege
            
            # Si NO tiene historial, permitimos a los de alto privilegio.
            return is_high_privilege

        return is_high_privilege

    def save_formset(self, request, form, formset, change):
        if formset.model == ChequeoItem:
            instances = formset.save(commit=False)
            for instance in instances:
                if not instance.usuario_completo_id: 
                    instance.usuario_completo = request.user
                instance.save()
            formset.save_m2m() 
            
        elif formset.model == Documento:
            instances = formset.save(commit=False)
            for instance in instances:
                if not instance.pk: 
                    instance.usuario_subida = request.user
                instance.save()
            formset.save_m2m()
        
        else:
            super().save_formset(request, form, formset, change)


# --- 3. Registro de Modelos Principales (EXISTENTE) ---
admin.site.register(Vehiculo, VehiculoAdmin)


class CompradorAdmin(SimpleHistoryAdmin):
    """Administrador para Comprador, mostrando documentos adjuntos."""
    list_display = ('nombre_completo', 'dni_cuit', 'telefono', 'tiene_deuda_pendiente')
    search_fields = ('nombre_completo', 'dni_cuit')
    inlines = [DocumentoClienteInline] 
    
    @admin.display(description='Tiene Deuda', boolean=True)
    def tiene_deuda_pendiente(self, obj):
        return obj.tiene_deuda_pendiente
    
    def save_formset(self, request, form, formset, change):
        if formset.model == DocumentoCliente:
            instances = formset.save(commit=False)
            for instance in instances:
                if not instance.pk: 
                    instance.usuario_subida = request.user
                instance.save()
            formset.save_m2m()
        else:
            super().save_formset(request, form, formset, change)

admin.site.register(Comprador, CompradorAdmin)


# --- 4. NUEVO INLINE: CUOTA ---
class CuotaInline(admin.TabularInline):
    """Permite ver y gestionar las cuotas dentro de la venta."""
    model = Cuota
    extra = 1
    fields = ('numero_cuota', 'monto_capital', 'fecha_vencimiento', 'fecha_pago', 'estado')
    
# --- 5. Definición y Registro del Administrador de Venta (ACTUALIZADO) ---

class VentaAdmin(SimpleHistoryAdmin):
    """Configuración de la visualización y gestión de la Venta."""
    
    @admin.action(description="Crear vehículo de Permuta en Inventario")
    def crear_vehiculo_permuta(self, request, queryset):
        if not request.user.is_superuser and not request.user.groups.filter(name='Administrador').exists():
            self.message_user(request, "Acceso denegado. Solo administradores pueden ejecutar esta acción.", level=messages.ERROR)
            return HttpResponseRedirect(request.get_full_path())

        if queryset.count() != 1:
            self.message_user(request, "Seleccione solo una venta para procesar la permuta.", level=messages.WARNING)
            return

        venta = queryset.first()
        
        if not venta.permuta_matricula:
            self.message_user(request, f"La venta ID {venta.id} no tiene matrícula de permuta registrada.", level=messages.ERROR)
            return
        if not venta.permuta_valor_tasacion or venta.permuta_valor_tasacion <= 0:
            self.message_user(request, f"La venta ID {venta.id} no tiene valor de tasación válido.", level=messages.ERROR)
            return
        if hasattr(venta, 'vehiculo_permutado') and venta.vehiculo_permutado is not None:
             self.message_user(request, f"El vehículo de permuta para la venta ID {venta.id} ya fue creado.", level=messages.WARNING)
             return

        try:
            nuevo_vehiculo = Vehiculo.objects.create(
                matricula=venta.permuta_matricula,
                precio_compra=venta.permuta_valor_tasacion, 
                origen_permuta=venta, 
                vin='PENDIENTE',
                marca='PERMUTA',
                modelo='PENDIENTE',
                anio=1900,
                estado_general='EN_REPARACION',
                precio_venta_estimado=venta.permuta_valor_tasacion
            )
            
            messages.success(request, f"Vehículo de permuta ({venta.permuta_matricula}) creado. Complete los datos técnicos y check-list.")
            
            from django.http import HttpResponseRedirect
            from django.urls import reverse
            
            return HttpResponseRedirect(reverse('admin:vehiculos_vehiculo_change', args=[nuevo_vehiculo.pk]))

        except Exception as e:
             if 'unique constraint' in str(e):
                 self.message_user(request, f"Error: Ya existe un vehículo con la matrícula {venta.permuta_matricula}.", level=messages.ERROR)
             else:
                 self.message_user(request, f"Error al crear el vehículo: {e}", level=messages.ERROR)
             return HttpResponseRedirect(request.get_full_path())
             

    list_display = (
        'vehiculo_matricula', 'comprador', 'precio_venta_final', 'entidad_financiera',
        'mostrar_deuda_pendiente', 'fecha_venta', 'ganancia_neta_realizada_display'
    )
    search_fields = ('vehiculo__matricula', 'comprador__nombre_completo', 'permuta_matricula')
    readonly_fields = ('ganancia_neta_realizada_display', 'mostrar_deuda_pendiente', 'fecha_venta') 
    
    fieldsets = (
        ('CLIENTE Y VEHÍCULO', {'fields': ('vehiculo', 'comprador')}),
        ('TRANSACCIÓN PRINCIPAL Y GANANCIA', {'fields': ('precio_venta_final', 'ganancia_neta_realizada_display'), 'classes': ('wide',)}),
        ('DETALLE DE REGISTRO', {'fields': ('fecha_venta',)}),
        ('COMPONENTE DE PAGO: EFECTIVO Y PERMUTA', {'fields': ('monto_efectivo', 'permuta_matricula', 'permuta_valor_tasacion')}),
        ('COMPONENTE DE PAGO: FINANCIACIÓN', {'fields': ('entidad_financiera', 'monto_financiado_capital', 'interes_aplicado_porc', 'numero_total_cuotas')}),
    )
    
    inlines = [CuotaInline] 

    actions = [crear_vehiculo_permuta] 

    @admin.display(description='Deuda Pendiente')
    def mostrar_deuda_pendiente(self, obj):
        deuda = obj.total_deuda_pendiente
        if deuda is None or deuda == 0:
            return 'Sin Deuda'
        
        deuda_formateada = f"${deuda:,.2f}"
        return format_html('<strong style="color: red;">{}</strong>', deuda_formateada)

    @admin.display(description='Matrícula del Vehículo')
    def vehiculo_matricula(self, obj):
        return obj.vehiculo.matricula

    @admin.display(description='Ganancia Neta', ordering='-precio_venta_final')
    def ganancia_neta_realizada_display(self, obj):
        valor = obj.ganancia_neta_realizada
        color = 'green' if valor >= 0 else 'red'
        valor_formateado = f"${valor:,.2f}"
        return format_html('<strong style="color: {}">{}</strong>', color, valor_formateado)

# --- 6. Registro de Venta y Cuota ---
admin.site.register(Venta, VentaAdmin)
admin.site.register(Cuota, SimpleHistoryAdmin)