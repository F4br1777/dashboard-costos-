# 📊 Dashboard Interactivo de Gestión de Costos de Nómina

## 👤 Información del Desarrollador
* **Autor:** Fabrizio Nahuel Ortiz
* **Título:** Técnico Superior en Desarrollo de Software
* **Origen:** San Juan, Argentina
---

## 📝 Descripción del Proyecto
Este sistema fue diseñado para centralizar y visualizar el análisis financiero de sueldos en una institución de salud. Permite a los administradores auditar gastos, comparar departamentos y proyectar costos de manera visual e intuitiva, eliminando la dependencia de planillas de cálculo estáticas y complejas.

## ⚙️ Arquitectura de la Solución (Proceso ETL)

El valor agregado de este proyecto radica en la transformación de datos crudos en conocimiento:

1.  **Procesamiento Inicial (Power BI):** * Se utilizaron dos fuentes de datos independientes (archivos Excel) proporcionadas por el área contable.
    * Mediante **Power Query**, se realizó la limpieza de datos, se normalizaron los formatos de moneda y fecha, y se ejecutó un "Join" (unión) de tablas utilizando el **CUIL** como clave primaria.
    * Se automatizaron cálculos críticos como SAC (Aguinaldo), contribuciones patronales, ART y Seguros.
    * **Resultado:** Un archivo maestro consolidado llamado `Nomina_Procesada.xlsx`.

2.  **Desarrollo del Dashboard (Python):**
    * Se construyó una aplicación web robusta con **Dash** (framework basado en React y Flask).
    * **Manejo de Datos:** Uso intensivo de la librería **Pandas** para filtrar y agrupar información en tiempo real.
    * **Visualización:** Gráficos dinámicos con **Plotly** que responden a filtros por sectores.
    * **Seguridad:** Capa de autenticación de usuario integrada.

## 🛠️ Stack Tecnológico
* **Power BI:** Motor de ETL y modelado de datos.
* **Python 3.13:** Backend y lógica de procesamiento.
* **Pandas:** Manipulación de dataframes complejos.
* **Dash & Plotly:** Interfaz de usuario y componentes visuales.
* **PyInstaller:** Para la distribución del software como ejecutable (.exe).

## 🚀 Cómo Ejecutar el Proyecto

1. **Instalación de librerías:**
   Ejecutar en la terminal:
   ```bash
   pip install pandas dash plotly openpyxl

2. **Lanzamiento 
   Ejecutar el script principal 
   python dashboard_costos.py 

3. **Acceso al sistema:
   Ingresa al navegador a http://127.0.0.1:8050 
   *Usuario: administrador
   *Contraseña: 12345

4. **Contenido del repositorio 
   *dashboard_costos.py: codigo fuente del dashboard.
   *Nomina_Procesada.xlsx: base de datis anonimizada(datos de prueba)
   *requirements.txt: dependencias del sistema
   lanzar_dashboard.bat: lanzador automatico para entornos Windows






























