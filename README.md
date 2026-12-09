# Comportamiento meteorológico en el Valle de Aburrá | SIATA 2018–2023

Dashboard interactivo desarrollado como parte de la **Tarea 4 – Comunicación de resultados mediante dashboard interactivo**, del curso Programación para el análisis de datos de la UNAD.

## Descripción del proyecto

Este proyecto presenta los resultados del análisis exploratorio de datos (EDA) realizado en la Tarea 3 mediante una aplicación interactiva construida con Streamlit. Su propósito es comunicar, en lenguaje accesible, el comportamiento de las variables meteorológicas y sus relaciones a profesionales interesados en el monitoreo atmosférico y la gestión del riesgo.

El conjunto de datos corresponde a 45.240 registros horarios del Sistema de Alerta Temprana de Medellín y el Valle de Aburrá (SIATA), de una estación ubicada en su sede principal, entre el 1 de enero de 2018 y el 28 de febrero de 2023. Contiene temperatura, presión, humedad relativa, velocidad y dirección del viento, radiación solar y precipitación. Se eligió por su utilidad para reconocer patrones meteorológicos que orienten futuras investigaciones sobre la predicción de lluvia.

El dashboard conserva los datos y procedimientos del EDA original: elimina las columnas redundantes `fecha.1` y `P2`, mantiene los valores faltantes, clasifica las temperaturas con los cuartiles del conjunto completo y presenta gráficos en sus unidades originales. No implementa imputación ni modelos predictivos. Las conclusiones generales se distinguen de los resultados obtenidos mediante los filtros interactivos.

## Dashboard publicado

**URL pública:** pendiente de publicación en Streamlit Community Cloud. Sustituir esta línea por el enlace real después de verificar el despliegue.

## Captura de pantalla

<!-- Después de ejecutar la aplicación, guardar una captura real como captura_dashboard.png junto a README.md y descomentar la línea siguiente. -->
<!-- ![Dashboard SIATA funcionando](captura_dashboard.png) -->

*Pendiente: incorporar una captura real del dashboard ejecutándose en el navegador.*

## Hallazgos principales del EDA

- La temperatura y la humedad relativa presentan una fuerte asociación inversa (r = −0,921). La radiación se asocia positivamente con la temperatura (r = 0,615) y negativamente con la humedad (r = −0,641). Estas asociaciones no demuestran causalidad.
- El 84,09 % de las horas no registró precipitación (38.041 registros); el 15,91 % restante sí (7.199 registros). Se identificaron 611 valores atípicos mediante el criterio IQR entre los registros de precipitación positiva, sin clasificarlos automáticamente como eventos meteorológicos extremos.
- La temperatura promedio diurna fue de 23,057 °C y la nocturna de 19,982 °C. La prueba t de Welch del EDA respaldó la diferencia de 3,075 °C, con la salvedad de la dependencia temporal de las mediciones.
- La presión presentó la menor variabilidad relativa (CV = 0,20 %), mientras que la precipitación presentó la mayor (436,71 %), influida por su media reducida y la abundancia de ceros.
- La radiación solar presenta un 40,73 % de valores faltantes. Se recomienda estudiar su patrón de ausencia y evaluar métodos de imputación antes de desarrollar modelos predictivos, respetando el orden temporal.

## Funcionalidades

| Sección | Contenido |
|---|---|
| Filtros | Selección de franja horaria y año, intervalo de precipitación y variable para las métricas. |
| Exploración de datos | Tabla interactiva, conteo, media, desviación estándar y mediciones válidas. |
| Visualizaciones | Frecuencias por categoría de temperatura (Parte 3.1), boxplot día/noche (3.2), evolución mensual de la precipitación (3.7) y humedad media según temperatura y lluvia (3.8). |
| Validación estadística | Reproducción de la prueba t de Welch de la Parte 1 sobre el conjunto original, con interpretación y limitaciones. |
| Hallazgos | Narrativa basada en la Parte 4 del notebook, acompañada de un gráfico de dispersión temperatura-humedad (3.4) y una gráfica circular de ocurrencia de lluvia (3.3). |

Todos los gráficos de las secciones de visualización y hallazgos, la tabla y las métricas descriptivas se actualizan con los filtros. La prueba estadística y el texto de conclusiones generales mantienen su alcance original para no confundir un subconjunto con el EDA completo. Las categorías de temperatura conservan los límites originales (percentiles 25 y 75).

## Estructura del repositorio

```text
siata-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── siata_crudo_18-23.csv
└── captura_dashboard.png       # añadir después de la ejecución
```

Usa el CSV original de la Tarea 3. La aplicación reconoce también el nombre `siata_crudo_18-23(1).csv`, por lo que puedes conservar el nombre del archivo descargado. El archivo suministrado ocupa aproximadamente 6 MB y no necesita muestreo ni reducción para este proyecto. No incluyas datos personales del notebook en un repositorio público.

## Instalación y ejecución local

1. Instalar Python 3.11 o 3.12 (recomendado).
2. Descargar los archivos del repositorio y colocar el CSV junto a `app.py`. Abrir una terminal en esa carpeta.
3. Crear un entorno virtual:

   ```bash
   python -m venv .venv
   ```

4. Activar el entorno. En Windows (PowerShell):

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   En macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

5. Instalar las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Ejecutar la aplicación:

   ```bash
   streamlit run app.py
   ```

7. Abrir <http://localhost:8501> en el navegador si no se abre automáticamente. Probar los filtros, restaurarlos a su selección inicial y verificar los valores de referencia.

## Publicación en Streamlit Community Cloud

1. Crear un repositorio público en GitHub y subir `app.py`, `requirements.txt`, `README.md` y el CSV original.
2. Iniciar sesión en <https://share.streamlit.io/> con la cuenta de GitHub.
3. Crear una aplicación desde el repositorio, seleccionar su rama principal (por ejemplo `main`) y especificar `app.py` como archivo principal.
4. Ejecutar el despliegue. Una vez disponible, abrir la URL pública y comprobar el funcionamiento de los filtros y los gráficos.
5. Actualizar este README con el enlace real y una captura del dashboard funcionando (guardar como `captura_dashboard.png`, descomentar la imagen y quitar el aviso pendiente). Subir también la captura a GitHub.

## Comprobaciones y limitaciones

Con los filtros iniciales, deben aparecer 45.240 registros, una temperatura media de aproximadamente 21,52 °C y una desviación estándar de 2,89 °C. En la prueba de Welch se esperan 21.749 mediciones diurnas y 21.810 nocturnas, con t ≈ 131,2158. El valor p se redondea numéricamente a cero en SciPy; esto no significa que la probabilidad sea exactamente cero.

Los gráficos se calculan a partir de las mediciones válidas de cada variable. Los acumulados mensuales pueden ser parciales cuando se filtran horas o intervalos de precipitación. Los datos provienen de una estación, el año 2023 solo incluye enero y febrero y las asociaciones observadas no demuestran causalidad ni capacidad predictiva.

El código es una base generada con apoyo de IA a partir del notebook y el CSV. El estudiante debe revisarlo, verificar su ejecución real y registrar en los ejercicios T4-A, T4-B y T4-C los prompts, modificaciones, decisiones y reflexión propios, según la guía del curso.

## Autor y contexto académico

- **Estudiante:** Jhoan Londoño Restrepo.
- **Curso:** Programación para el análisis de datos (203008069).
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD).
- **Actividad:** Tarea 4 – Comunicación de resultados mediante dashboard interactivo.
- **Fecha:** diciembre de 2026.

## Referencias

- Sistema de Alerta Temprana de Medellín y el Valle de Aburrá (SIATA). Dataset meteorológico 2018–2023 utilizado en la Tarea 3.
- Londoño Restrepo, J. (2026). *Tarea 3 – Componente práctico: Análisis exploratorio de datos (EDA)* [Notebook académico]. UNAD.
- Streamlit. [Documentación oficial](https://docs.streamlit.io/).
