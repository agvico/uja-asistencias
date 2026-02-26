import pdfplumber
import pandas as pd
import re
import os
from typing import List, Dict

def extraer_asistencia_emails(pdf_path: str) -> List[str]:
    """
    Extrae los correos electrónicos de un PDF de asistencia de la UJA.
    """
    datos_emails = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # El documento suele tener una sola página
            if not pdf.pages:
                return []
                
            pagina = pdf.pages[0]
            # La lógica original salta las primeras líneas y la última
            # El strip() y el filtrado por emails es más robusto
            texto_completo = pagina.extract_text()
            
            if texto_completo:
                # Buscamos patrones de correo de la UJA: algo@red.ujaen.es o algo@ujaen.es
                emails = re.findall(r'[A-Za-z0-9\._%+-]+@(red\.)?ujaen\.es', texto_completo.lower())
                # recojo los matches completos (findall con grupos puede ser tricky, usamos una regex sin grupos para findall simplificado si es posible)
                emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', texto_completo)
                
                # Filtrar solo los de ujaen.es para mayor seguridad según el script original
                emails_uja = [email for email in emails if 'ujaen.es' in email.lower()]
                
                # Eliminar duplicados manteniendo orden
                vistos = set()
                for email in emails_uja:
                    if email.lower() not in vistos:
                        datos_emails.append(email.lower())
                        vistos.add(email.lower())

        return datos_emails
    except Exception as e:
        print(f"Error procesando PDF: {e}")
        return []

def generar_csv_asistencia(emails: List[str], output_path: str):
    """
    Genera un CSV a partir de una lista de emails.
    """
    df = pd.DataFrame(emails, columns=['Correo'])
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
