"""Dashboard del EDA meteorológico SIATA — Tarea 4 (UNAD)."""
from pathlib import Path
import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy.stats import ttest_ind

BASE = Path(__file__).resolve().parent
VARIABLES = {
    'Temperatura': ('Temperatura', '°C'),
    'Presion': ('Presión atmosférica', 'hPa'),
    'Humedad': ('Humedad relativa', '%'),
    'VeloViento': ('Velocidad del viento', 'm/s'),
    'DireViento': ('Dirección del viento', '°'),
    'Radiacion': ('Radiación solar', 'W/m²'),
    'Precipitacion': ('Precipitación', 'mm'),
}
FRANJAS = ['Diurna', 'Nocturna']
CATEGORIAS = ['Baja', 'Media', 'Alta']
LLUVIA = ['Sin lluvia', 'Con lluvia']
AZUL, VERDE, GRIS = '#176B91', '#16877B', '#ABBBC7'


def etiqueta(variable):
    nombre, unidad = VARIABLES[variable]
    return f'{nombre} ({unidad})'


def numero(valor, decimales=2):
    """Formato de lectura en español; no confunde faltantes con ceros."""
    if pd.isna(valor):
        return 'Sin datos'
    return f'{valor:,.{decimales}f}'.replace(',', '@').replace('.', ',').replace('@', '.')


@st.cache_data(show_spinner=False)
def cargar_datos(ruta, version):
    # version (fecha de modificación) invalida la caché si cambia el CSV.
    df = pd.read_csv(ruta)
    # Misma limpieza que en Tarea 3, Parte 0.
    df = df.drop(columns=['fecha.1', 'P2'], errors='ignore')
    requeridas = ['fecha', *VARIABLES]
    faltan = set(requeridas) - set(df.columns)
    if faltan:
        raise ValueError(f'Faltan columnas: {", ".join(sorted(faltan))}')
    df = df[requeridas].copy()
    df['fecha'] = pd.to_datetime(df['fecha'], errors='coerce')
    for col in VARIABLES:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.sort_values('fecha').reset_index(drop=True)
    horas = df['fecha'].dt.hour
    df['Franja'] = pd.Categorical(
        np.where(horas.isna(), None, np.where(horas.between(6, 17), 'Diurna', 'Nocturna')),
        categories=FRANJAS,
    )
    df['Anio'] = df['fecha'].dt.year
    # Cuartiles del EDA completo: no se recalculan al mover los filtros.
    q1, q3 = df['Temperatura'].quantile([.25, .75])
    df['Categoria_Temperatura'] = pd.cut(
        df['Temperatura'], [-np.inf, q1, q3, np.inf], labels=CATEGORIAS,
        ordered=True,
    )
    df['Ocurrencia_lluvia'] = pd.cut(
        df['Precipitacion'], [-np.inf, 0, np.inf], labels=LLUVIA,
    ).where(df['Precipitacion'].ge(0))
    return df, float(q1), float(q3)


@st.cache_data(show_spinner=False)
def prueba_original(df):
    """Reproduce la prueba t de Welch de Tarea 3, Parte 1."""
    dia = df.loc[df['Franja'].eq('Diurna'), 'Temperatura'].dropna()
    noche = df.loc[df['Franja'].eq('Nocturna'), 'Temperatura'].dropna()
    prueba = ttest_ind(dia, noche, equal_var=False)
    return len(dia), len(noche), dia.mean(), noche.mean(), prueba.statistic, prueba.pvalue


def filtrar(df, franjas, anios, rango, limites):
    mascara = df['Franja'].isin(franjas) & df['Anio'].isin(anios)
    # En el rango completo se conserva el universo original, incluidos faltantes.
    if rango != limites:
        mascara &= df['Precipitacion'].between(*rango)
    return df.loc[mascara]


def figura(titulo, xlabel='', ylabel='', figsize=(7, 4)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set(title=titulo, xlabel=xlabel, ylabel=ylabel)
    ax.grid(axis='y', alpha=.20)
    ax.set_axisbelow(True)
    sns.despine(ax=ax)
    return fig, ax


def mostrar(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def grafico_categorias(df):
    # Parte 3.1: frecuencias, incluyendo temperaturas faltantes.
    conteo = (df['Categoria_Temperatura'].cat.add_categories(['Faltante'])
              .fillna('Faltante').value_counts(sort=False))
    fig, ax = figura('Registros por categoría de temperatura', 'Categoría', 'Registros')
    barras = ax.bar(conteo.index, conteo.values, color=[AZUL, AZUL, AZUL, GRIS])
    ax.bar_label(barras, labels=[numero(v, 0) for v in conteo], padding=3)
    ax.set_ylim(0, max(1, conteo.max() * 1.18))
    mostrar(fig)


def grafico_franjas(df):
    # Parte 3.2: caja y bigotes, mismos límites IQR del notebook.
    datos = df.dropna(subset=['Temperatura', 'Franja'])
    if datos.empty:
        st.info('No hay temperaturas disponibles para este gráfico.')
        return
    fig, ax = figura('Temperatura durante el día y la noche', 'Franja horaria', 'Temperatura (°C)')
    sns.boxplot(data=datos, x='Franja', y='Temperatura', order=FRANJAS,
                whis=1.5, color='#8CC6DC', fliersize=2, ax=ax)
    mostrar(fig)
    st.caption('La línea central de cada caja es la mediana; los puntos aislados son valores poco habituales, no necesariamente errores.')


def grafico_lluvia(df):
    # Parte 3.3: proporciones de horas, no volumen acumulado.
    conteo = df['Ocurrencia_lluvia'].value_counts(sort=False)
    conteo = conteo[conteo > 0]
    if conteo.empty:
        st.info('No hay registros válidos de precipitación en la selección.')
        return
    fig, ax = plt.subplots(figsize=(6, 4))
    colores = {'Sin lluvia': '#CBDCE5', 'Con lluvia': AZUL}
    ax.pie(conteo.values, labels=conteo.index, autopct='%1.1f%%',
           startangle=90, colors=[colores[c] for c in conteo.index],
           wedgeprops={'edgecolor': 'white'}, textprops={'fontsize': 10})
    ax.set_title('¿Con qué frecuencia llueve?')
    mostrar(fig)
    st.caption(f'Proporciones de {numero(conteo.sum(), 0)} horas con datos válidos; no representan el volumen de lluvia.')


def grafico_relacion(df, x='Temperatura', y='Humedad'):
    # Parte 3.4: pares de mayor asociación del EDA (sin recalcular el ranking).
    datos = df[[x, y]].dropna()
    if datos.empty:
        st.info('No hay mediciones simultáneas para estas dos variables.')
        return
    fig, ax = figura(f'{VARIABLES[x][0]} y {VARIABLES[y][0].lower()}', etiqueta(x), etiqueta(y))
    ax.scatter(datos[x], datos[y], s=10, alpha=.17, color=AZUL, linewidths=0,
               rasterized=True)
    mostrar(fig)
    r = datos[x].corr(datos[y]) if len(datos) > 1 and datos[x].nunique() > 1 and datos[y].nunique() > 1 else np.nan
    st.caption(f'{numero(len(datos), 0)} mediciones simultáneas. Correlación: {numero(r, 3)} (de −1 a +1; no implica causalidad).')


def grafico_mensual(df):
    # Parte 3.7: sumas mensuales de horas seleccionadas y media móvil de 12 meses.
    serie = df.dropna(subset=['fecha']).set_index('fecha')['Precipitacion'].sort_index()
    if serie.dropna().empty:
        st.info('No hay precipitación disponible para la serie temporal.')
        return
    mensual = serie.resample('MS').sum(min_count=1)
    movil = mensual.rolling(12, min_periods=12).mean()
    fig, ax = figura('Precipitación por mes', 'Fecha', 'Precipitación acumulada (mm)', (12, 4))
    ax.plot(mensual.index, mensual, marker='o', markersize=3, color=AZUL,
            label='Acumulado de horas seleccionadas')
    if movil.notna().any():
        ax.plot(movil.index, movil, color=VERDE, linewidth=2.4, label='Promedio móvil de 12 meses')
    ax.legend(loc='best', frameon=False)
    fig.autofmt_xdate()
    mostrar(fig)
    st.caption('Con filtros activos, las sumas pueden ser parciales y no equivaler al total real del mes. Los meses sin datos quedan vacíos; la media móvil requiere 12 meses consecutivos con datos.')


def grafico_combinado(df):
    # Parte 3.8: humedad media por categoría de temperatura y lluvia.
    datos = df.dropna(subset=['Categoria_Temperatura', 'Humedad', 'Ocurrencia_lluvia'])
    if datos.empty:
        st.info('No hay registros completos para comparar la humedad entre grupos.')
        return
    resumen = (datos.groupby(['Categoria_Temperatura', 'Ocurrencia_lluvia'], observed=True)
               ['Humedad'].mean().unstack().reindex(index=CATEGORIAS, columns=LLUVIA))
    fig, ax = figura('Humedad media según temperatura y lluvia', 'Categoría de temperatura', 'Humedad media (%)')
    posiciones = np.arange(len(CATEGORIAS))
    for j, (grupo, color) in enumerate(zip(LLUVIA, [GRIS, AZUL])):
        valores = resumen[grupo]
        validos = valores.notna().to_numpy()
        if validos.any():
            barras = ax.bar(posiciones[validos] + (j - .5) * .34, valores.to_numpy()[validos],
                            width=.34, label=grupo, color=color)
            ax.bar_label(barras, fmt='%.1f', padding=3, fontsize=9)
    ax.set_xticks(posiciones, CATEGORIAS)
    ax.set_ylim(0, 110)
    ax.legend(frameon=False)
    mostrar(fig)
    st.caption('Las barras ausentes indican grupos sin mediciones completas; no equivalen a humedad cero.')


def main():
    st.set_page_config(page_title='SIATA | Análisis meteorológico', page_icon='🌦️', layout='wide')
    sns.set_theme(style='whitegrid', context='notebook', font_scale=.95)
    st.title('Comportamiento meteorológico en el Valle de Aburrá')
    st.markdown('**SIATA · Exploración de registros horarios | 2018–2023**')
    st.caption('Tarea 4 · Programación para el análisis de datos · UNAD')
    st.write('Explora cómo varían la temperatura, la humedad y la precipitación en la estación estudiada, como apoyo al monitoreo meteorológico y a futuras investigaciones sobre lluvia.')

    # Se admiten el nombre original del notebook y el nombre del archivo adjunto.
    ruta = next((BASE / n for n in ['siata_crudo_18-23.csv', 'siata_crudo_18-23(1).csv']
                 if (BASE / n).is_file()), None)
    if ruta is None:
        st.error('No se encontró el CSV. Coloca siata_crudo_18-23.csv o siata_crudo_18-23(1).csv junto a app.py.')
        st.stop()
    try:
        df, q1, q3 = cargar_datos(str(ruta), ruta.stat().st_mtime_ns)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        st.error(f'No se pudo cargar el dataset: {exc}')
        st.stop()
    if df.empty or df['fecha'].dropna().empty or df['Precipitacion'].dropna().empty:
        st.error('El dataset no contiene los registros de fecha y precipitación necesarios.')
        st.stop()

    with st.sidebar:
        st.header('Filtros interactivos')
        st.caption('La exploración y los gráficos responden a estos filtros.')
        franjas = st.multiselect('Franja horaria', FRANJAS, default=FRANJAS)
        st.caption('Diurna: 06:00–17:59 · Nocturna: 18:00–05:59.')
        opciones_anios = sorted(df['Anio'].dropna().astype(int).unique().tolist())
        anios = st.multiselect('Año', opciones_anios, default=opciones_anios)
        limites = (math.floor(df['Precipitacion'].min() * 100) / 100,
                   math.ceil(df['Precipitacion'].max() * 100) / 100)
        if limites[0] < limites[1]:
            rango = st.slider('Precipitación por hora (mm)', min_value=limites[0],
                              max_value=limites[1], value=limites, step=.01)
        else:
            rango = limites
        variable = st.selectbox('Variable para las métricas', list(VARIABLES), format_func=etiqueta)
        st.caption('2023 solo incluye enero y febrero. La prueba estadística mantiene el conjunto original.')

    seleccion = filtrar(df, franjas, anios, rango, limites)
    es_completo = len(seleccion) == len(df)
    st.caption(f'Cobertura original: {df.fecha.min():%d/%m/%Y} – {df.fecha.max():%d/%m/%Y} · {numero(len(df), 0)} registros horarios.')
    st.subheader('1. Exploración de datos')
    valores = seleccion[variable].dropna()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Registros filtrados', numero(len(seleccion), 0))
    c2.metric('Media', f'{numero(valores.mean())} {VARIABLES[variable][1]}' if not valores.empty else 'Sin datos')
    c3.metric('Desviación estándar', f'{numero(valores.std())} {VARIABLES[variable][1]}' if len(valores) > 1 else 'Sin datos')
    c4.metric('Mediciones válidas', numero(len(valores), 0))
    st.caption(f'Variable: {etiqueta(variable)}. La media es el promedio y la desviación estándar indica cuánto varían los datos respecto a él. Se omiten faltantes solo en el cálculo correspondiente.')
    tabla = seleccion.drop(columns='Anio').rename(columns={**{k: etiqueta(k) for k in VARIABLES},
        'fecha': 'Fecha y hora', 'Franja': 'Franja horaria',
        'Categoria_Temperatura': 'Categoría de temperatura', 'Ocurrencia_lluvia': 'Ocurrencia de lluvia'})
    st.dataframe(tabla, hide_index=True, use_container_width=True, height=290)
    if seleccion.empty:
        st.warning('La selección no contiene registros. Amplía el rango o selecciona otra franja o año para ver gráficos.')

    st.subheader('2. Visualizaciones')
    if not seleccion.empty:
        a, b = st.columns(2)
        with a:
            grafico_categorias(seleccion)
            st.caption(f'Categorías fijas del EDA: baja ≤ {numero(q1, 3)} °C; media hasta {numero(q3, 3)} °C; alta por encima. Son límites relativos al conjunto original.')
        with b:
            grafico_franjas(seleccion)
        grafico_mensual(seleccion)
        grafico_combinado(seleccion)
    else:
        st.info('No hay gráficos disponibles para la selección actual.')

    st.subheader('3. Validación estadística')
    st.info('Resultado original de la Tarea 3, Parte 1. Esta comparación no cambia con los filtros, porque reproduce la prueba sobre el periodo completo.')
    nd, nn, md, mn, t, p = prueba_original(df)
    a, b, c = st.columns(3)
    a.metric('Temperatura media diurna', f'{numero(md, 3)} °C')
    b.metric('Temperatura media nocturna', f'{numero(mn, 3)} °C')
    c.metric('Diferencia día − noche', f'{numero(md-mn, 3)} °C')
    st.write(f'En el periodo estudiado, las temperaturas del día fueron en promedio {numero(md-mn, 2)} °C superiores a las de la noche. La prueba estadística de Welch encontró evidencia de una diferencia entre ambos grupos.')
    st.write('Esta comparación describe el ciclo diario en la estación estudiada. Las mediciones de horas cercanas pueden estar relacionadas entre sí, por lo que el resultado debe interpretarse con cautela; no demuestra una relación causal ni permite generalizar a toda la región.')
    with st.expander('Detalle técnico de la prueba original'):
        st.markdown('**Prueba t de Welch (dos muestras, bilateral).** H₀: las medias diurna y nocturna son iguales. H₁: son diferentes. Nivel de significancia: 0,05.')
        st.write(f'Muestras válidas: día = {numero(nd, 0)}; noche = {numero(nn, 0)}. Estadístico t = {numero(t, 4)}.')
        st.write('Valor p: demasiado pequeño para representarse con la precisión numérica utilizada (SciPy devuelve 0,0).' if p == 0 else f'Valor p = {p:.6e}.')
        st.write('Decisión: se rechaza H₀ al nivel de 0,05.' if p < .05 else 'Decisión: no se rechaza H₀ al nivel de 0,05.')

    st.subheader('4. Hallazgos')
    st.caption('Narrativa basada en el análisis integrador de la Tarea 3 (periodo completo). Los dos gráficos de esta sección sí responden a los filtros.')
    st.markdown('''**¿Qué analicé?**

Se estudiaron 45.240 registros horarios de siete variables meteorológicas, obtenidos en una estación del SIATA ubicada en su sede principal, entre enero de 2018 y febrero de 2023. El objetivo fue comprender el comportamiento de las condiciones atmosféricas y reconocer patrones que orienten futuras investigaciones sobre eventos de precipitación.

**¿Qué encontré?**

En el periodo completo, las horas más cálidas tendieron a presentar menor humedad relativa. La radiación solar también estuvo asociada con mayores temperaturas y menor humedad. El 84,09 % de las horas no presentó lluvia, mientras que el 15,91 % sí registró precipitación. La presión fue relativamente estable, en contraste con las grandes diferencias observadas en la lluvia. Además, las temperaturas fueron mayores durante el día y, en promedio, la humedad y la precipitación fueron mayores durante la noche.''')
    if not es_completo:
        st.info('Los gráficos siguientes muestran solo la selección actual. Sus proporciones y relaciones pueden diferir de los hallazgos del periodo completo.')
    if not seleccion.empty:
        a, b = st.columns(2)
        with a:
            grafico_relacion(seleccion)
        with b:
            grafico_lluvia(seleccion)
    st.markdown('''**¿Qué significa?**

Estos patrones son compatibles con los cambios atmosféricos que ocurren a lo largo del día. Sin embargo, observar que dos variables cambian juntas no demuestra que una sea la causa de la otra. La abundancia de horas secas y los episodios de lluvia poco habituales sugieren que conviene distinguir entre la ocurrencia de lluvia y su cantidad. Los resultados corresponden a una estación y no necesariamente describen todo el Valle de Aburrá.

**¿Qué se recomendaría?**

Se recomienda estudiar las condiciones atmosféricas de las horas anteriores a los eventos de lluvia, conservar los registros de precipitación poco habituales para su revisión y evaluar modelos predictivos respetando el orden temporal. También es importante revisar los datos faltantes, especialmente los de radiación solar (40,73 %), antes de emplearlos en modelos. Estas acciones podrían contribuir al monitoreo meteorológico y a la gestión del riesgo, pero todavía no se ha establecido la capacidad predictiva de las variables.''')
    with st.expander('Alcance y calidad de los datos'):
        faltantes = df[list(VARIABLES)].isna().sum()
        calidad = pd.DataFrame({'Variable': [VARIABLES[k][0] for k in faltantes.index],
                                'Registros faltantes': faltantes.to_numpy(),
                                'Porcentaje (%)': (faltantes / len(df) * 100).round(2).to_numpy()})
        st.dataframe(calidad, hide_index=True, use_container_width=True)
        st.write('No se imputaron datos ni se eliminaron valores atípicos. Los gráficos usan las mediciones disponibles para cada variable o par de variables. La imputación con Prophet fue una propuesta futura del EDA, no una transformación aplicada.')
    st.divider()
    st.caption('Fuente: dataset SIATA utilizado en Tarea 3 · Jhoan Londoño Restrepo · Universidad Nacional Abierta y a Distancia (UNAD) · 2026.')


if __name__ == '__main__':
    main()
