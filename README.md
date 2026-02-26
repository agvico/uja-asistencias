# UJA Asistencias Web

Esta aplicación permite extraer los correos electrónicos de los alumnos de los PDFs de asistencia generados por la Universidad de Jaén (UJA) y convertirlos en un fichero CSV limpio.

## Características

- 🚀 Interfaz moderna y rápida.
- 📁 Drag & Drop para subir archivos.
- 🐳 Despliegue sencillo con Docker y Docker Compose.
- 🔒 Privacidad: Procesamiento local en el contenedor.

## Despliegue con Portainer / Docker Compose

Para desplegar esta aplicación en tu servidor con Portainer, puedes usar el siguiente `docker-compose.yml`:

```yaml
version: '3.8'

services:
  web:
    image: python:3.11-slim
    container_name: uja-asistencias
    ports:
      - "8000:8000"
    volumes:
      - ./app/uploads:/code/app/uploads
    # ... resto de la configuración o simplemente copia el repo y haz build
```

**Instrucciones rápidas:**

1. Clona este repositorio o copia los archivos.
2. Ejecuta:
   ```bash
   docker-compose up -d --build
   ```
3. Accede a `http://localhost:8000` (o la IP de tu servidor).

## Desarrollo Local

Si quieres ejecutarlo sin Docker:

1. Instala las dependencias: `pip install -r requirements.txt`
2. Ejecuta: `python -m app.main`
