import os
from django.shortcuts import get_object_or_404
from django.http import FileResponse, Http404, HttpResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings 
from mimetypes import guess_type 

# Importamos los modelos Documento, Gasto y DocumentoCliente
from .models import Documento, Gasto, DocumentoCliente 


@login_required 
def documento_seguro(request, documento_id):
    """
    Vista Portero para Documentos del VEHÍCULO (Títulos, etc.).
    """
    try:
        documento = get_object_or_404(Documento, pk=documento_id)
        
        # 2. VERIFICACIÓN DE PERMISOS (Solo personal de la agencia)
        if not request.user.is_staff:
            return HttpResponse("Acceso denegado. No tienes permisos para ver este documento.", status=403)
        
        file_path = documento.archivo.path 
        
        if os.path.exists(file_path):
            mime_type, encoding = guess_type(file_path)
            if not mime_type:
                mime_type = 'application/octet-stream' 
            
            response = FileResponse(open(file_path, 'rb'), content_type=mime_type) 
            response['Content-Disposition'] = f'inline; filename="{documento.descripcion}{os.path.splitext(file_path)[1]}"'

            return response
        else:
            raise Http404 

    except Http404:
        raise Http404("Documento no encontrado o ruta incorrecta.")
    except Exception as e:
        return HttpResponse(f"Error interno al procesar el documento: {e}", status=500)


@login_required 
def comprobante_seguro(request, gasto_id):
    """
    Vista Portero para Comprobantes de GASTOS (Tickets/Facturas).
    """
    try:
        gasto = get_object_or_404(Gasto, pk=gasto_id)
        
        if not request.user.is_staff:
            return HttpResponse("Acceso denegado. No tienes permisos para ver este comprobante.", status=403)
        
        if not gasto.comprobante:
            return HttpResponse("No hay comprobante adjunto para este gasto.", status=404)

        file_path = gasto.comprobante.path 
        
        if os.path.exists(file_path):
            mime_type, encoding = guess_type(file_path)
            if not mime_type:
                mime_type = 'application/octet-stream'

            response = FileResponse(open(file_path, 'rb'), content_type=mime_type) 
            response['Content-Disposition'] = f'inline; filename="{gasto.descripcion}_comprobante{os.path.splitext(file_path)[1]}"'
            return response
        else:
            raise Http404 

    except Http404:
        raise Http404("Comprobante no encontrado o ruta incorrecta.")
    except Exception as e:
        return HttpResponse(f"Error interno: {e}", status=500)


@login_required 
def documento_cliente_seguro(request, documento_cliente_id):
    """
    🌟 NUEVA VISTA PORTERO: Sirve documentos del CLIENTE (DNI, Recibos) de forma segura.
    """
    try:
        documento = get_object_or_404(DocumentoCliente, pk=documento_cliente_id)
        
        # 2. VERIFICACIÓN DE PERMISOS (Solo personal de la agencia)
        if not request.user.is_staff:
            return HttpResponse("Acceso denegado. No tienes permisos para ver este documento del cliente.", status=403)
        
        file_path = documento.archivo.path 
        
        if os.path.exists(file_path):
            mime_type, encoding = guess_type(file_path)
            if not mime_type:
                mime_type = 'application/octet-stream' 
            
            response = FileResponse(open(file_path, 'rb'), content_type=mime_type) 
            # El nombre de archivo usa el tipo de documento del cliente
            response['Content-Disposition'] = f'inline; filename="{documento.get_tipo_documento_display()}_cliente{os.path.splitext(file_path)[1]}"'

            return response
        else:
            raise Http404 

    except Http404:
        raise Http404("Documento del cliente no encontrado o ruta incorrecta.")
    except Exception as e:
        return HttpResponse(f"Error interno al procesar el documento del cliente: {e}", status=500)