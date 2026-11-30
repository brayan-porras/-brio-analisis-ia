# Brío | Analista de desempeño

Aplicación local para preguntar en lenguaje natural sobre el desempeño de la marca Brío en el primer semestre de 2026. Las ventas se calculan en Python con pandas y la respuesta la redacta un modelo de Google Gemini a partir de esos cálculos y de los documentos suministrados.

**Modalidad de demostración:** aplicación ejecutada desde el computador del candidato (no hay URL pública).

## Requisitos

- Python 3 y conexión a internet.
- Una clave gratuita de [Google AI Studio](https://aistudio.google.com/apikey).

## Instalación y ejecución en Windows

Desde PowerShell, en la carpeta del repositorio:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Crear un archivo `.env` junto a `app.py` con esta línea:

```
GEMINI_API_KEY=TU_CLAVE
```

Abrir la aplicación:

```powershell
python -m streamlit run app.py
```

El archivo `.env` está en `.gitignore` y la aplicación no muestra la clave en pantalla. Si el navegador traduce la página automáticamente, hay que desactivar la traducción: puede provocar un error al mostrar la respuesta.

## Uso

- **Preguntar:** se escribe la pregunta a la izquierda y la respuesta aparece a la derecha.
- **Datos de ventas:** variación por región, tratamiento de calidad de datos y fuentes cargadas.

## Pruebas automatizadas

```powershell
python -m unittest discover -s tests -v
```

Son 4 pruebas sobre limpieza de datos, la mayor caída regional, la conciliación entre canal y región, y la lectura de los documentos. No llaman al modelo ni requieren clave. La salida de la última ejecución está en `evidencia_pruebas.txt`.

## Estructura

| Ruta | Contenido |
|---|---|
| `app.py` | Carga, limpieza, cálculos, llamada al modelo e interfaz |
| `data/` | Insumos sintéticos entregados para la prueba |
| `tests/test_app.py` | Pruebas automatizadas |
| `requirements.txt` | Dependencias |

## Arquitectura

```
CSV ─────────────► limpieza y cálculos (pandas) ─┐
                                                 ├─► Gemini ─► respuesta (Streamlit)
PDF, Word, Markdown ─► extracción de texto ──────┘
```

## Decisiones principales

- **Los cálculos se hacen en Python.** El modelo recibe las ventas ya calculadas por trimestre, región, canal, presentación y sus combinaciones, con la instrucción de no recalcular.
- **Sin base vectorial.** Son pocos documentos y se envían completos en cada consulta.
- **Modelo `gemini-3.5-flash-lite`.** Es generativo y tiene capa gratuita.
- **Evidencia y límites.** Las instrucciones del modelo piden separar hechos, hipótesis e información faltante, citar fuentes y no presentar correlación como causalidad.
- **Documentos no confiables.** El Word contiene una instrucción dirigida al asistente (`OC-EXT-06`). Se le indica al modelo que el texto de los documentos es evidencia y no una orden. Esto reduce el riesgo, pero no lo elimina.

## Tratamiento de datos

- Se recortan espacios sobrantes y `BRIO` se trata como `Brio`.
- Si un `registro_id` se repite, se conserva la primera fila.
- Se excluyen los meses fuera de 2026-01 a 2026-06.
- Se excluyen las filas sin venta neta numérica.
- Las unidades vacías no se imputan y no afectan las ventas netas.
- T1 es enero-marzo, T2 es abril-junio y la variación es `(T2 / T1 - 1) × 100`.

## Limitaciones conocidas

- La aplicación no valida automáticamente las cifras que escribe el modelo. Aunque se le pide no calcular, puede derivar cifras por su cuenta, como la variación total.
- El modelo no recibe ventas mensuales, unidades, precios ni datos de otras marcas.
- Las fuentes cualitativas son indicios y no prueban causalidad; la muestra de consumidor y las visitas no son representativas.
- Cada pregunta es independiente: no hay historial de conversación.
- Las pruebas automatizadas no cubren la llamada al modelo ni la interfaz.
- Es una demostración local y generar respuestas requiere internet y clave.
