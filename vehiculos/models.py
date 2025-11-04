# ======================================================================================
# Archivo: vehiculos/models.py - CORRECCIÓN DE ELIMINACIÓN
# Objetivo: Eliminar la lógica de seguridad estricta para resolver el error 403/PermissionDenied.
# ======================================================================================
from django.db import models
from django.contrib.auth import get_user_model
from simple_history.models import HistoricalRecords
from django.db.models import Sum
from django.db.models.functions import Coalesce 
from django.core.exceptions import PermissionDenied
from datetime import date, timedelta 
from decimal import Decimal 

# Obtenemos el modelo de usuario activo de Django (para la auditoría)
User = get_user_model()

# -------------------------------------------------------------------
# Opciones y Constantes para Solidez y Transparencia
# -------------------------------------------------------------------

TIPO_GASTO_CHOICES = [
    ('TRF', 'Transferencia'),
    ('RPR', 'Reparación'),
    ('TRM', 'Trámite'),
    ('VAR', 'Varios / Otros'),
]

TIPO_TRAMITE_CHOICES = [
    ('TIT', 'Título del Automotor'),
    ('VTV', 'Certificado de VTV'),
    ('DOM', 'Informe de Estado de Dominio'),
    ('F08', 'Formulario 08'),
    ('RCT', 'Recibo de Pago de Trámite'),
    ('OTROS', 'Otros Trámites'),
]

ESTADO_TRAMITE_CHOICES = [
    ('PENDIENTE', '🔴 Pendiente'),
    ('EN_CURSO', '🟡 En Curso'),
    ('COMPLETADO', '🟢 Completado'),
]

TIPO_DOCUMENTO_CHOICES = [
    ('TITULO', 'Título Automotor'),
    ('FACT_CP', 'Factura de Compra'),
    ('FACT_RP', 'Factura de Reparación'),
    ('PAPELES', 'Documento de Trámite/Legal'),
    ('RECIBO', 'Recibo de Pago'),
]

ESTADO_CUOTA_CHOICES = [
    ('PAGADA', '🟢 Pagada'),
    ('PENDIENTE', '🟡 Pendiente'),
    ('VENCIDA', '🔴 Vencida'),
]

# 🌟 NUEVAS OPCIONES PARA DOCUMENTACIÓN DEL CLIENTE (FASE 28)
TIPO_DOCUMENTO_CLIENTE_CHOICES = [
    ('DNI', 'DNI (Frente y Dorso)'),
    ('SERV', 'Recibo/Factura de Servicio'),
    ('SUELDO', 'Recibo de Sueldo'), # Permite subir 3 o más recibos
    ('GRNT', 'Documento de Garantía/Aval'),
    ('OTROS', 'Otros Documentos Cliente'),
]


# -------------------------------------------------------------------
# 1. MODELO VEHICULO: La Ficha Maestra (CON CAMPO DE PERMUTA)
# -------------------------------------------------------------------

class Vehiculo(models.Model):
    # Datos de Identificación
    vin = models.CharField(max_length=17, unique=True, verbose_name="Número VIN")
    matricula = models.CharField(max_length=10, unique=True, verbose_name="Matrícula/Dominio") 
    marca = models.CharField(max_length=50)
    modelo = models.CharField(max_length=50)
    anio = models.IntegerField(verbose_name="Año de Fabricación")

    # --- CAMPOS DEL TÍTULO AUTOMOTOR (COMPLETO) ---
    titular_nombre = models.CharField(max_length=150, blank=True, null=True, verbose_name="Nombre/Razón Social del Titular")
    titular_documento = models.CharField(max_length=20, blank=True, null=True, verbose_name="DNI/CUIT del Titular")
    titular_domicilio = models.CharField(max_length=255, blank=True, null=True, verbose_name="Domicilio Registrado")
    uso = models.CharField(max_length=50, blank=True, null=True, verbose_name="Uso (Particular/Comercial)")
    numero_motor = models.CharField(max_length=50, blank=True, null=True, verbose_name="Número de Motor")
    numero_chasis = models.CharField(max_length=50, blank=True, null=True, verbose_name="Número de Chasis")
    registro_seccional = models.CharField(max_length=100, blank=True, null=True, verbose_name="Registro Seccional (DNRPA)")
    numero_titulo = models.CharField(max_length=50, blank=True, null=True, verbose_name="Número de Título (DNRPA)")
    # ----------------------------------------------------------------------
    
    # Datos Financieros
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio de Compra")
    precio_venta_estimado = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Venta Estimado")

    # Datos de Gestión
    fecha_adquisicion = models.DateField(auto_now_add=True)
    estado_general = models.CharField(
        max_length=20, 
        default='EN_VENTA', 
        choices=[('EN_VENTA', 'En Venta'), ('VENDIDO', 'Vendido'), ('REPARACION', 'En Reparación')],
        verbose_name="Estado General"
    )

    # 🌟 CAMPO NUEVO: Vínculo de Trazabilidad de Permuta
    origen_permuta = models.OneToOneField(
        'Venta',
        on_delete=models.SET_NULL, # Si la venta se borra, no borramos el vehículo
        null=True,
        blank=True,
        related_name='vehiculo_permutado',
        verbose_name="Origen de Permuta (Venta)"
    )

    history = HistoricalRecords()

    # -------------------------------------------------------------------
    # PROPIEDADES CALCULADAS
    # -------------------------------------------------------------------

    @property
    def costo_total_adquisicion(self):
        """Calcula el costo total: Precio de Compra + Suma de todos los Gastos."""
        # Se usa Coalesce para manejar el caso donde no hay gastos y evitar un error None
        total_gastos = self.gastos.aggregate(total=Coalesce(Sum('monto'), Decimal('0.00')))['total']
        return self.precio_compra + total_gastos

    @property
    def ganancia_proyectada(self):
        """Calcula la ganancia potencial: Precio Venta Estimado - Costo Total de Adquisición."""
        return self.precio_venta_estimado - self.costo_total_adquisicion

    @property
    def listo_para_transferir(self):
        """Verifica si todos los trámites obligatorios están Completados."""
        tramites_obligatorios = self.tramites.filter(es_obligatorio=True)

        if not tramites_obligatorios.exists():
            return True

        tramites_completados = tramites_obligatorios.filter(estado='COMPLETADO').count()

        return tramites_completados == tramites_obligatorios.count()

    # --- MÉTODO DE SEGURIDAD (Restricción de Eliminación ELIMINADA) ---
    # ELIMINAMOS EL MÉTODO DELETE QUE CAUSABA EL ERROR DE PERMISOS.
    # El control de eliminación ahora es 100% manejado por has_delete_permission en admin.py.
    # -------------------------------------------------------------------


    def __str__(self):
        return f"{self.marca} {self.modelo} ({self.matricula})"

    class Meta:
        verbose_name = "Vehículo"
        verbose_name_plural = "Inventario de Vehículos"


# -------------------------------------------------------------------
# 2. MODELO GASTO: Trazabilidad Financiera
# -------------------------------------------------------------------

class Gasto(models.Model):
    vehiculo = models.ForeignKey(
        Vehiculo, 
        on_delete=models.CASCADE, 
        related_name='gastos', 
        verbose_name="Vehículo Asociado"
    )
    tipo_gasto = models.CharField(max_length=3, choices=TIPO_GASTO_CHOICES, verbose_name="Tipo de Gasto")
    monto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Monto")
    descripcion = models.TextField(verbose_name="Descripción/Proveedor")
    fecha_gasto = models.DateField(auto_now_add=True)

    comprobante = models.FileField(
        upload_to='comprobantes/%Y/%m/', 
        null=True, 
        blank=True, 
        verbose_name="Comprobante Adjunto (Ticket/Factura)"
    )

    history = HistoricalRecords()
    
    def __str__(self):
        return f"Gasto {self.get_tipo_gasto_display()} de {self.monto} en {self.vehiculo.matricula}"

    class Meta:
        verbose_name = "Gasto"
        verbose_name_plural = "Gastos por Vehículo"


# -------------------------------------------------------------------
# 3. MODELO TRAMITE: Cumplimiento Legal
# -------------------------------------------------------------------

class Tramite(models.Model):
    vehiculo = models.ForeignKey(
        Vehiculo, 
        on_delete=models.CASCADE, 
        related_name='tramites',
        verbose_name="Vehículo Asociado"
    )
    nombre = models.CharField(max_length=5, choices=TIPO_TRAMITE_CHOICES, verbose_name="Nombre del Trámite")
    estado = models.CharField(max_length=15, choices=ESTADO_TRAMITE_CHOICES, default='PENDIENTE')
    es_obligatorio = models.BooleanField(default=True, verbose_name="Es Obligatorio para Venta")
    fecha_completado = models.DateField(null=True, blank=True)
    observaciones = models.TextField(null=True, blank=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.get_nombre_display()} - {self.get_estado_display()} ({self.vehiculo.matricula})"
    class Meta:
        verbose_name = "Trámite"
        verbose_name_plural = "Gestión de Trámites"
        unique_together = ('vehiculo', 'nombre') 


# -------------------------------------------------------------------
# 4. MODELO DOCUMENTO: Gestión Segura de Archivos del Vehículo
# -------------------------------------------------------------------

class Documento(models.Model):
    vehiculo = models.ForeignKey(
        Vehiculo, 
        on_delete=models.CASCADE, 
        related_name='documentos',
        verbose_name="Vehículo Asociado"
    )
    tipo_documento = models.CharField(max_length=10, choices=TIPO_DOCUMENTO_CHOICES, verbose_name="Tipo de Documento")
    descripcion = models.CharField(max_length=255, verbose_name="Descripción del Archivo")
    archivo = models.FileField(upload_to='documentos/%Y/%m/%d/', verbose_name="Archivo (PDF/IMG)")
    usuario_subida = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Usuario que Subió")
    fecha_subida = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_tipo_documento_display()} - {self.vehiculo.matricula}"
    class Meta:
        verbose_name = "Documento"
        verbose_name_plural = "Documentos Legales"


# -------------------------------------------------------------------
# 7. NUEVO MODELO: COMPRADOR (Cliente Final)
# -------------------------------------------------------------------

class Comprador(models.Model):
    nombre_completo = models.CharField(max_length=200, verbose_name="Nombre Completo/Razón Social")
    dni_cuit = models.CharField(max_length=20, unique=True, verbose_name="DNI / CUIT")
    domicilio = models.CharField(max_length=255, verbose_name="Domicilio Completo")
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    
    @property
    def tiene_deuda_pendiente(self):
        """Verifica si el comprador tiene cuotas pendientes o vencidas en cualquier venta."""
        return self.ventas.filter(cuotas__estado__in=['PENDIENTE', 'VENCIDA']).exists()

    history = HistoricalRecords()

    def __str__(self):
        return f"{self.nombre_completo} ({self.dni_cuit})"

    class Meta:
        verbose_name = "Comprador"
        verbose_name_plural = "Clientes Compradores"

# -------------------------------------------------------------------
# 9. NUEVO MODELO: DOCUMENTO CLIENTE (Gestión Segura de Archivos del Comprador)
# -------------------------------------------------------------------

class DocumentoCliente(models.Model):
    comprador = models.ForeignKey(
        Comprador, 
        on_delete=models.CASCADE, 
        related_name='documentos_cliente', 
        verbose_name="Cliente Asociado"
    )
    tipo_documento = models.CharField(max_length=10, choices=TIPO_DOCUMENTO_CLIENTE_CHOICES, verbose_name="Tipo de Documento")
    descripcion = models.CharField(max_length=255, verbose_name="Descripción del Archivo")
    archivo = models.FileField(upload_to='documentos_cliente/%Y/%m/%d/', verbose_name="Archivo (PDF/IMG)")
    usuario_subida = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Usuario que Subió")
    fecha_subida = models.DateTimeField(auto_now_add=True)
    
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.get_tipo_documento_display()} - {self.comprador.dni_cuit}"
    
    class Meta:
        verbose_name = "Documento del Comprador"
        verbose_name_plural = "Documentos del Comprador"


# -------------------------------------------------------------------
# 8. MODELO CUOTA (Gestión de Deuda Propia)
# -------------------------------------------------------------------

class Cuota(models.Model):
    venta = models.ForeignKey(
        'Venta', 
        on_delete=models.CASCADE,
        related_name='cuotas',
        verbose_name="Venta Asociada"
    )
    numero_cuota = models.IntegerField()
    monto_capital = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Monto (Capital + Interés)")
    fecha_vencimiento = models.DateField()
    fecha_pago = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=10, choices=ESTADO_CUOTA_CHOICES, default='PENDIENTE')
    
    history = HistoricalRecords()

    def __str__(self):
        return f"Cuota {self.numero_cuota} de Venta {self.venta.id} ({self.get_estado_display()})"

    class Meta:
        verbose_name = "Cuota"
        verbose_name_plural = "Registro de Cuotas"
        unique_together = ('venta', 'numero_cuota')


# -------------------------------------------------------------------
# 6. NUEVO MODELO: CHECK-LIST DE RECEPCIÓN (Inventario Físico)
# -------------------------------------------------------------------

class ChequeoItem(models.Model):
    vehiculo = models.OneToOneField(
        Vehiculo,
        on_delete=models.CASCADE,
        related_name='chequeo',
        verbose_name="Vehículo para Check-list"
    )

    # Inventario Físico
    rueda_auxilio = models.BooleanField(default=False, verbose_name="Rueda de Auxilio")
    gato_herramientas = models.BooleanField(default=False, verbose_name="Gato/Herramientas")
    manuales_llaves = models.BooleanField(default=False, verbose_name="Manuales y Segunda Llave")
    matafuegos = models.BooleanField(default=False, verbose_name="Botiquín/Matafuegos")

    # Verificación Legal y de Taller
    service_al_dia = models.BooleanField(default=False, verbose_name="Service Al Día")
    verificacion_policial = models.BooleanField(default=False, verbose_name="Verificación Policial Aprobada")
    
    # Auditoría
    usuario_completo = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True, verbose_name="Completado por")
    fecha_completado = models.DateTimeField(auto_now_add=True)
    observaciones_recepcion = models.TextField(blank=True, verbose_name="Observaciones de Recepción")

    history = HistoricalRecords()

    @property
    def is_completo(self):
        """Verifica si todos los items críticos están OK."""
        return (self.rueda_auxilio and self.gato_herramientas and self.manuales_llaves and self.verificacion_policial)
        
    def __str__(self):
        return f"Check-list de {self.vehiculo.matricula}"

    class Meta:
        verbose_name = "Check-list"
        verbose_name_plural = "Check-list de Recepción"


# -------------------------------------------------------------------
# 5. MODELO VENTA: Cierre Financiero (Lógica de Generación de Cuotas)
# -------------------------------------------------------------------

class Venta(models.Model):
    vehiculo = models.OneToOneField(
        Vehiculo,
        on_delete=models.CASCADE,
        related_name='venta',
        verbose_name="Vehículo Vendido"
    )
    # Reemplazamos 'comprador_nombre' por ForeignKey al nuevo modelo Comprador
    comprador = models.ForeignKey(Comprador, on_delete=models.PROTECT, related_name='ventas', verbose_name="Cliente Comprador")
    
    # Datos principales de la transacción
    precio_venta_final = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Venta Final")
    fecha_venta = models.DateField(auto_now_add=True)
    
    # --- DETALLE DE COMPONENTES DE PAGO ---
    monto_efectivo = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Monto en Efectivo/Transferencia")
    
    # Permuta
    permuta_matricula = models.CharField(max_length=10, null=True, blank=True, verbose_name="Matrícula del Vehículo en Permuta")
    permuta_valor_tasacion = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Valor de Tasación Permuta")
    
    # Financiación
    monto_financiado_capital = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Capital Financiado (Sin Interés)")
    interes_aplicado_porc = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'), verbose_name="Interés Aplicado (%)")
    
    ENTIDAD_FINANCIADORA_CHOICES = [
        ('AGENCIA', 'Agencia (Financiación Propia)'),
        ('BANCO', 'Banco/Financiera Externa'),
    ]
    entidad_financiera = models.CharField(max_length=10, choices=ENTIDAD_FINANCIADORA_CHOICES, verbose_name="Entidad Financiadora")
    
    # 🌟 NUEVO CAMPO: Total de Cuotas para Financiación Propia (CLAVE)
    numero_total_cuotas = models.IntegerField(
        default=0, 
        verbose_name="Número Total de Cuotas", 
        help_text="Solo aplica si Entidad Financiadora es 'Agencia'. Debe ser mayor a cero si hay capital financiado."
    )
    
    # --- PROPIEDADES CALCULADAS ---
    @property
    def monto_total_financiado(self):
        """Calcula el capital + interés."""
        if self.monto_financiado_capital > Decimal('0.00'):
            interes_factor = Decimal('1.00') + (self.interes_aplicado_porc / Decimal('100.00'))
            return (self.monto_financiado_capital * interes_factor).quantize(Decimal('0.01'))
        return Decimal('0.00')

    @property
    def total_deuda_pendiente(self):
        """Suma de cuotas pendientes e impagas (solo si es financiación propia)."""
        if self.entidad_financiera == 'AGENCIA':
            # Usa el related_name 'cuotas' definido en el modelo Cuota
            return self.cuotas.filter(estado__in=['PENDIENTE', 'VENCIDA']).aggregate(Sum('monto_capital'))['monto_capital__sum'] or Decimal('0.00')
        return Decimal('0.00')

    @property
    def ganancia_neta_realizada(self):
        """Calcula la ganancia final: Precio Venta Final - Costo Total Adquisición."""
        return self.precio_venta_final - self.vehiculo.costo_total_adquisicion

    # --- LÓGICA DE GUARDADO ---
    def save(self, *args, **kwargs):
        is_new = self.pk is None 
        
        # 1. Lógica de cambio de estado a VENDIDO
        if self.vehiculo.estado_general != 'VENDIDO':
            self.vehiculo.estado_general = 'VENDIDO'
            self.vehiculo.save(update_fields=['estado_general']) 
            
        # 2. Guardamos la Venta primero para obtener el ID (self.pk)
        super().save(*args, **kwargs) 

        # 3. GENERACIÓN AUTOMÁTICA DE CUOTAS
        if is_new and self.entidad_financiera == 'AGENCIA' and self.monto_financiado_capital > Decimal('0.00') and self.numero_total_cuotas > 0:
            
            from datetime import timedelta
            
            total_a_financiar = self.monto_total_financiado
            num_cuotas = self.numero_total_cuotas
            
            monto_cuota_base = (total_a_financiar / Decimal(num_cuotas)).quantize(Decimal('0.01'))
            
            cuotas_a_crear = []
            fecha_base = self.fecha_venta
            
            for i in range(1, num_cuotas + 1):
                fecha_vencimiento = fecha_base + timedelta(days=30 * i) 
                
                cuotas_a_crear.append(
                    Cuota(
                        venta=self,
                        numero_cuota=i,
                        monto_capital=monto_cuota_base,
                        fecha_vencimiento=fecha_vencimiento,
                        estado='PENDIENTE'
                    )
                )
            
            Cuota.objects.bulk_create(cuotas_a_crear)
            
            # Ajuste Final por Redondeo (Garantiza que el total de cuotas sea igual al monto total financiado)
            monto_creado = sum(c.monto_capital for c in cuotas_a_crear)
            diferencia = total_a_financiar - monto_creado
            
            if diferencia != Decimal('0.00'):
                ultima_cuota = cuotas_a_crear[-1]
                ultima_cuota.monto_capital += diferencia
                ultima_cuota.save()

    history = HistoricalRecords()

    def __str__(self):
        return f"Venta {self.id} a {self.comprador.nombre_completo} ({self.vehiculo.matricula})"
    
    class Meta:
        verbose_name = "Venta"
        verbose_name_plural = "Registro de Ventas"