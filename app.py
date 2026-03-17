import streamlit as st
from fpdf import FPDF
import os
from datetime import date
import textwrap

# ==========================================
# Configuración de la página
# ==========================================
st.set_page_config(page_title="Evaluación DC & Virtual Infra", layout="wide")

st.title("Formulario de Evaluación de DC and Virtual Infrastructure")
st.markdown("### Partner de Cisco: Typhoon Technology")
st.markdown("Complete este cuestionario simplificado para descubrir la arquitectura de Security recomendada para sus proyectos.")
st.markdown("---")

# ==========================================
# 1. Información General del Proyecto
# ==========================================
st.header("1. Información General del Proyecto")
col1, col2 = st.columns(2)

with col1:
    empresa = st.text_input("Nombre de la empresa")
    contacto = st.text_input("Contacto principal")
    correo = st.text_input("Correo electrónico")
    puesto = st.text_input("Puesto")

with col2:
    am_cisco = st.text_input("AM de Cisco")
    resp_best = st.text_input("Responsable de Best", value="Ana")
    fecha = st.date_input("Fecha de evaluación", value=date.today())
    vertical = st.selectbox("Vertical de negocio", 
                            ["Finanzas", "Retail", "Manufactura", "Salud", "Educación", "Gobierno", "Tecnología", "Otro"])

st.markdown("---")

# ==========================================
# 2. Dominios de Evaluación
# ==========================================
st.header("2. Dominios de Evaluación")

def crear_seccion(titulo, opciones_lista, placeholder_texto):
    with st.expander(titulo, expanded=True):
        opciones = st.multiselect(f"Seleccione las características actuales para: {titulo}", opciones_lista)
        comentarios = st.text_area(f"Comentarios adicionales - {titulo}", placeholder=placeholder_texto)
    return opciones, comentarios

st.markdown("### Data Center Controls")
red_op, red_com = crear_seccion("A. Controles de Red", ["Segmentación de red y Firewalls", "Microsegmentación para protección de datos", "IPS/IDS desplegado", "Cifrado de datos en tránsito", "Monitoreo continuo de tráfico"], "Ejemplo: ¿Cuentan con firewalls para crear una arquitectura segmentada? ¿Hay protección anti-DDoS?")
sis_op, sis_com = crear_seccion("B. Controles de Sistema", ["Sistemas de control de acceso (RBAC)", "Protección contra malware y registro de auditoría", "Seguridad en base de datos y aplicaciones", "Gestión de parches operativos"], "Ejemplo: ¿Se aplica el principio de menor privilegio? ¿Existen evaluaciones regulares de vulnerabilidad de aplicaciones?")
admin_op, admin_com = crear_seccion("C. Controles Administrativos", ["Implementación de política Zero Trust", "Políticas de seguridad documentadas", "Plan de respuesta a incidentes", "Capacitación de empleados y concientización"], "Ejemplo: ¿Cuentan con documentación y actualización regular de políticas de seguridad? ¿Se realizan simulacros de incidentes?")
comp_op, comp_com = crear_seccion("D. Controles de Cumplimiento y Auditoría", ["Cumplimiento regulatorio (HIPAA, GDPR, PCI-DSS)", "Mantenimiento de certificaciones (SOC 1/2)", "Auditorías de seguridad internas/externas y Pentesting", "Reportes de incidentes y documentación"], "Ejemplo: ¿Se adhieren a normativas específicas de la industria? ¿Tienen mecanismos de escaneo de vulnerabilidades y pentesting?")

st.markdown("### Virtual Infrastructure Controls")
hyp_op, hyp_com = crear_seccion("E. Controles de Hipervisor y VMs", ["Configuraciones seguras de hipervisor", "Aislamiento de VMs y control de comunicación", "Hardening y parchado de VMs", "Asignación de recursos (evitar agotamiento)", "Protección de cargas de trabajo y microsegmentación"], "Ejemplo: ¿Las VMs están correctamente aisladas? ¿Están las cargas de trabajo definidas y protegidas contra expansiones no controladas?")
vnet_op, vnet_com = crear_seccion("F. Controles de Red Virtual", ["Configuración de switches virtuales y segmentación", "Firewalls virtuales e IDS/IPS", "Monitoreo de tráfico de red virtual para anomalías"], "Ejemplo: ¿Se aísla adecuadamente el tráfico en las redes virtuales? ¿Hay políticas de monitoreo activas en los switches virtuales?")
acc_op, acc_com = crear_seccion("G. Control de Acceso y Autenticación", ["Acceso a interfaces de gestión (MFA habilitado)", "Control de Acceso Basado en Roles (RBAC) para infraestructura virtual"], "Ejemplo: ¿El acceso a las plataformas de gestión de hipervisores cuenta con Autenticación Multifactor (MFA)?")
data_op, data_com = crear_seccion("H. Protección de Datos y Privacidad", ["Cifrado de datos (en VMs y en tránsito)", "Procedimientos de Backup y Recuperación"], "Ejemplo: ¿Cómo gestionan las llaves de cifrado? ¿Se verifica la integridad de las copias de seguridad de las VMs?")
log_op, log_com = crear_seccion("I. Monitoreo y Logging", ["Registro centralizado (Hipervisores, VMs, Red)", "Detección de anomalías e intrusiones"], "Ejemplo: ¿Existe una retención de logs adecuada y sistemas configurados para alertar sobre actividades inusuales?")
ir_op, ir_com = crear_seccion("J. Respuesta a Incidentes (Entornos Virtuales)", ["Plan de respuesta a incidentes específico virtual", "Capacidades forenses en el entorno virtual"], "Ejemplo: ¿Tienen herramientas para recopilar y analizar datos forenses dentro de la infraestructura virtual?")
cont_op, cont_com = crear_seccion("K. Cumplimiento, Continuidad y Resiliencia", ["Gestión de vulnerabilidades y escaneo", "Plan de recuperación ante desastres (DRP) para cargas", "Configuraciones de Alta Disponibilidad (HA)"], "Ejemplo: ¿Se evalúa y remedia oportunamente cualquier vulnerabilidad? ¿Se prueban los mecanismos de conmutación por error (failover)?")

st.markdown("---")

# ==========================================
# Funciones Auxiliares PDF
# ==========================================
def limpiar_texto(texto):
    """Sanitiza el texto para evitar errores de codificación en FPDF y divide cadenas largas."""
    if not texto: return "Ninguna"
    
    reemplazos = {'á':'a', 'é':'e', 'í':'i', 'ó':'o', 'ú':'u', 'ñ':'n', 'Á':'A', 'É':'E', 'Í':'I', 'Ó':'O', 'Ú':'U', 'Ñ':'N', '¿':'?', '¡':'!'}
    texto_limpio = str(texto)
    for orig, nuevo in reemplazos.items():
        texto_limpio = texto_limpio.replace(orig, nuevo)
        
    texto_limpio = texto_limpio.replace('\n', ' ')
    
    # Aquí está el blindaje contra el FPDFException: 
    # Forzamos un espacio cada 80 caracteres si hay cadenas contiguas gigantes.
    palabras = texto_limpio.split()
    palabras_seguras = []
    for p in palabras:
        if len(p) > 80:
            palabras_seguras.append(" ".join(textwrap.wrap(p, 80)))
        else:
            palabras_seguras.append(p)
            
    texto_final = " ".join(palabras_seguras)
    return texto_final.encode('latin-1', 'replace').decode('latin-1')

def generar_recomendaciones(todas_opciones):
    opciones_str = " ".join([" ".join(op) for op in todas_opciones]).lower()
    recomendaciones = []
    
    if "firewall" in opciones_str or "segmentación" in opciones_str or "ips" in opciones_str:
        recomendaciones.append("- Cisco Secure Firewall: Para segmentacion de red fisica/virtual, prevencion de intrusiones y control avanzado.")
    if "microsegmentación" in opciones_str or "cargas de trabajo" in opciones_str or "vms" in opciones_str or "aislamiento" in opciones_str:
        recomendaciones.append("- Cisco Secure Workload (Tetration): Para microsegmentacion zero-trust, analisis de dependencias y proteccion de cargas.")
    if "monitoreo" in opciones_str or "anomalías" in opciones_str or "telemetría" in opciones_str:
        recomendaciones.append("- Cisco Secure Network Analytics (Stealthwatch): Para visibilidad de red, deteccion de anomalias e inteligencia.")
    if "mfa" in opciones_str or "rbac" in opciones_str or "zero trust" in opciones_str or "autenticación" in opciones_str:
        recomendaciones.append("- Cisco Duo: Para autenticacion multifactor (MFA), evaluacion de postura de dispositivos y Zero Trust Network Access.")
    if "malware" in opciones_str or "forense" in opciones_str or "incidentes" in opciones_str:
        recomendaciones.append("- Cisco Secure Endpoint: Para proteccion avanzada de endpoints, respuesta a incidentes y analisis retrospectivo.")
    if "vulnerabilidades" in opciones_str or "cumplimiento" in opciones_str or "auditorías" in opciones_str or "pentesting" in opciones_str:
        recomendaciones.append("- Cisco Vulnerability Management (Kenna): Para priorizacion de riesgos basada en inteligencia de amenazas.")
    if "logging" in opciones_str or "respuesta" in opciones_str or "centralizado" in opciones_str:
        recomendaciones.append("- Cisco XDR: Para centralizar la visibilidad de eventos, automatizar flujos de trabajo del SOC y agilizar respuestas.")
        
    if not recomendaciones:
        recomendaciones.append("- Cisco XDR & Cisco Secure Firewall: Arquitectura base recomendada para iniciar la proteccion y visibilidad integral.")
        
    return recomendaciones

# ==========================================
# Generación de PDF
# ==========================================
class PDF(FPDF):
    def header(self):
        # Logos más pequeños y mejor posicionados
        if os.path.exists("logo_typhoon.jpg"): self.image("logo_typhoon.jpg", 10, 8, 22)
        if os.path.exists("logo_cisco.jpg"): self.image("logo_cisco.jpg", 175, 8, 22)
        
        self.set_y(15)
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Acta de Evaluacion - DC and Virtual Infrastructure', 0, 1, 'C')
        self.set_font('Arial', 'I', 10)
        self.cell(0, 10, 'Elaborado por: Best - Typhoon Technology', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Pagina {self.page_no()}', 0, 0, 'C')

def crear_pdf():
    pdf = PDF()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # 1. Info General
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "1. Informacion General del Cliente", 0, 1)
    pdf.set_font("Arial", '', 10)
    
    w_label = 25
    w_data = 65
    
    # Tabla sin bordes
    pdf.cell(w_label, 7, "Empresa:", border=0); pdf.cell(w_data, 7, limpiar_texto(empresa)[:30], border=0)
    pdf.cell(w_label, 7, "Vertical:", border=0); pdf.cell(w_data, 7, limpiar_texto(vertical), border=0, ln=1)
    pdf.cell(w_label, 7, "Correo:", border=0); pdf.cell(w_data, 7, limpiar_texto(correo)[:30], border=0)
    pdf.cell(w_label, 7, "Fecha:", border=0); pdf.cell(w_data, 7, str(fecha), border=0, ln=1)
    pdf.cell(w_label, 7, "Contacto:", border=0); pdf.cell(w_data, 7, limpiar_texto(contacto)[:30], border=0)
    pdf.cell(w_label, 7, "AM Cisco:", border=0); pdf.cell(w_data, 7, limpiar_texto(am_cisco)[:30], border=0, ln=1)
    pdf.cell(w_label, 7, "Puesto:", border=0); pdf.cell(w_data, 7, limpiar_texto(puesto)[:30], border=0)
    pdf.cell(w_label, 7, "Resp. Best:", border=0); pdf.cell(w_data, 7, limpiar_texto(resp_best)[:30], border=0, ln=1)
    pdf.ln(5)

    # 2. Respuestas
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "2. Cuestionario de Evaluacion y Respuestas", 0, 1)
    
    secciones_pdf = [
        ("A. Controles de Red", red_op, red_com), ("B. Controles de Sistema", sis_op, sis_com),
        ("C. Controles Administrativos", admin_op, admin_com), ("D. Controles de Cumplimiento y Auditoria", comp_op, comp_com),
        ("E. Controles de Hipervisor y VMs", hyp_op, hyp_com), ("F. Controles de Red Virtual", vnet_op, vnet_com),
        ("G. Control de Acceso y Autenticacion", acc_op, acc_com), ("H. Proteccion de Datos y Privacidad", data_op, data_com),
        ("I. Monitoreo y Logging", log_op, log_com), ("J. Respuesta a Incidentes", ir_op, ir_com),
        ("K. Cumplimiento, Continuidad y Resiliencia", cont_op, cont_com)
    ]

    for titulo, opciones, comentarios in secciones_pdf:
        pdf.set_font("Arial", 'B', 10)
        pdf.set_x(15)
        pdf.cell(0, 6, limpiar_texto(titulo), 0, 1)
        pdf.set_font("Arial", '', 9)
        
        opciones_str = ", ".join(opciones) if opciones else ""
        pdf.set_x(15)
        pdf.multi_cell(0, 5, f"Selecciones: {limpiar_texto(opciones_str)}")
        
        if comentarios:
            pdf.set_x(15)
            pdf.multi_cell(0, 5, f"Detalle adicional: {limpiar_texto(comentarios)}")
        pdf.ln(2)

    pdf.add_page()
    
    # 3. Recomendaciones
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "3. Soluciones Cisco Recomendadas", 0, 1)
    pdf.set_font("Arial", '', 10)
    
    todas_las_opciones = [op for _, op, _ in secciones_pdf]
    recoms = generar_recomendaciones(todas_las_opciones)
    
    for rec in recoms:
        pdf.set_x(15)
        pdf.multi_cell(0, 6, rec)
        pdf.ln(2)
        
    pdf.ln(2)
    pdf.set_text_color(0, 0, 255)
    pdf.set_x(15)
    pdf.cell(0, 6, "Link de referencia del portafolio Cisco Security", 0, 1, link="https://www.cisco.com/site/us/en/products/index.html#tabs-9da71fbd27-item-1288c79d71-tab")
    pdf.set_text_color(0, 0, 0)
    
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 9)
    nota_legal = "Nota importante: Esta informacion es una sugerencia preliminar generada a partir de los datos proporcionados. Queda estrictamente sujeta a los comentarios, validacion tecnica y diseno formal por parte de un profesional preventa o arquitecto de soluciones certificado de Typhoon Technology."
    pdf.set_x(15)
    pdf.multi_cell(0, 5, nota_legal)

    nombre_archivo = f"Security_Assessment_DC&VirtualInfra_{empresa.replace(' ', '_') if empresa else 'Cliente'}.pdf"
    pdf.output(nombre_archivo)
    return nombre_archivo

if st.button("Generar y Descargar Reporte PDF"):
    if not empresa:
        st.warning("Por favor, ingrese el nombre de la empresa antes de generar el documento.")
    else:
        try:
            file_name = crear_pdf()
            with open(file_name, "rb") as f:
                bytes_data = f.read()
            st.success("¡PDF generado exitosamente!")
            st.download_button(
                label="📥 Descargar Documento PDF",
                data=bytes_data,
                file_name=file_name,
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"Ocurrió un error al generar el PDF: {e}")