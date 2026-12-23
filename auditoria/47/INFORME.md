# Auditoría 47: `agentes/codex_*` y `HUECOS_CODEX.md`

23-12-2026. Nada de lo existente se ha tocado. Lo nuevo está solo en `auditoria/47/`.
Distingo **[ejecutado]** (lo he recalculado hoy) de **[leído]** (solo lo he leído).

## Veredicto

Los 18 informes `codex_*` y `HUECOS_CODEX.md` son honrados: todo lo que he podido recalcular sale
igual, hasta el byte. El problema no es lo que dicen, es lo que nadie recogió: hallazgos concretos
que se quedaron en el informe de zona y no llegaron a ningún ESTADO ni al documento de la IAG. Y
`HUECOS` tiene una cifra sin fuente.

## Lo que cuadra [ejecutado]

- `codex_nov_b`: 7.183 archivos, 1.327,72 MB, 271 duplicados, 7,83 MB. Exacto.
- `codex_nov_d`: 10.251 archivos, 1.108.721.135 bytes, 4.503 duplicados. Exacto.
- `codex_nov_e`: 13.173 archivos, 2.225.692.071 bytes, 10.874 únicos, 2.299 duplicados. Exacto.
  `awk -F'\t' '{n++;s+=$2;if($4!="")d++} END{print n,s,d}' agentes/codex_nov_e/inventario.tsv`
- `HUECOS` §1: las 19 carpetas que declara vacías lo están (0 archivos cada una; `2026-09-06/est`
  tiene 1, el `.DS_Store` que el propio texto dice). `2026-10-20` existe y está vacía;
  `2026-10-30` y `2026-10-31` no existen.
- `HUECOS` §2.1: las cifras de la campaña del 22-dic están en el original
  `…/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Reports/status.json`: 0 trabajos Slurm,
  32 ZIP con CRC correcto, 2.993 entradas, 46 de 68 recuperadas, 22 pendientes, 197,5+3.343,5 =
  3.541 GPU-horas, WL19 82,59792 vs 71,75359 = +15,1133 %, 3.205 preguntas, aviso CINECA del 18-dic
  con `body_verified: true`, certificado válido 00:59–12:59. Los porcentajes +6,2033 % y +6,2022 %
  los he rehecho y salen.
- `HUECOS` §5: las seis correcciones que dice haber aplicado están aplicadas en los tres ESTADO.

## Fallos

**Medios**

1. **Cifra sin fuente en `agentes/HUECOS_CODEX.md:144`:** «515 subagentes y 931 revisiones sin
   archivo». No aparece en ningún otro documento (`grep -rn "931" --include='*.md' agentes/`) y no
   la reproduce ninguna medida: en `~/.codex/sessions/2026` hay **267** archivos y
   `~/.codex/session_index.jsonl` tiene **1.005** líneas [ejecutado]. El hueco es real; el número no
   está sostenido.
2. **Hallazgos que nadie recogió y que importan hoy, con el disco a ~1,0 GiB libres:**
   - `codex_oct_a/INFORME.md` §2: 360 fotogramas PNG que **no se pueden regenerar**, porque
     `2026-10-04/…/work/render.py:5` lee dos logotipos de `/var/folders/…/codex-file-preview-*`
     que ya no existen. Comprobado hoy [ejecutado]: las dos carpetas no existen y los fotogramas
     ocupan **618.819.584 bytes**. Ni «render.py» ni «fotogramas» aparecen en ningún ESTADO ni en
     HUECOS.
   - `codex_oct29_4a/INFORME.md`: los 10 ZIP de la biblioteca de guiones siguen en disco y suman
     **2.254.016.716 bytes** exactos; los 9 que no son el final suman **1.881.931.104 bytes** y
     ninguno contiene un guion que falte en la carpeta final [ejecutado el recuento de tamaños; la
     comparación por huella es del lector]. Es el borrado seguro más grande del inventario y nadie
     ha hecho una lista única de candidatos.
   - `codex_oct_a` §2 (ZIP de fotos duplicados, 72 MB) y `codex_nov_d` §3.4 (censo de OneDrive:
     192.871 archivos, 760.211.250.016 bytes lógicos, todos no residentes) tampoco llegaron a
     ningún ESTADO [ejecutado: `grep -l` sobre los tres ESTADO y HUECOS, 0 aciertos].
3. **Método que no llegó a la IAG.** De las 11 ideas de `codex_oct29_resto/INFORME.md` §6 y de la
   escala de evidencia en cinco estados de `codex_dic_a2/INFORME.md` §4, solo dos conceptos
   («desconocido» como tercer estado y la caducidad de la memoria) están en `IAG_TODO_LO_UTIL.md`
   [ejecutado, `grep -il`]. Falta sobre todo **«un test usado para elegir deja de ser test»**, que
   es justo la fuga entre ajuste y examen que vigila `phi_core/CRITERIO.md`, y **«que varios
   modelos emparentados coincidan no es prueba independiente»**.
4. **El hueco de `~/.codex/sessions` estaba declarado pero sin medir, y parte no se puede llenar.**
   Medido hoy: 267 archivos (34 `.jsonl` + 233 `.zst`), **489.788.746 bytes**, del **4-nov al
   22-dic**; en `archived_sessions` hay **1** archivo (17-sep, 27.502.457 bytes). De agosto a
   octubre no se conserva nada: esa parte del hueco es irrecuperable, y HUECOS no lo dice.
   Dato aprovechable: el **7-nov tiene 40 registros**, justo el día que `codex_nov_c2` no leyó.

**Leves**

5. `HUECOS` §1 dice «126 subcarpetas de primer nivel»; hoy son **127**
   (`find . -maxdepth 2 -mindepth 2 -type d -path './2026-*' | wc -l` en `Documents/Codex`), sin
   subcarpetas ocultas. Diferencia de una, sin efecto en las conclusiones.
6. `agentes/codex_nov_b/inventario.py` **no excluye credenciales** (el equivalente
   `agentes/codex_sep/inv.py` sí lo hace: marca `.env`, `auth.json`, `.pem`, `.key` como NOLEÍDO) y
   calcula la huella leyendo el archivo entero en memoria. En su árbol no había credenciales
   [ejecutado: 0 aciertos en `inventario.tsv`], así que no hubo daño; el defecto es latente.

## Mejoras, con medida antes y después

1. **`auditoria/47/inventario_corregido.py`** (copia corregida; el original no se toca). Medido
   sobre un árbol de prueba con `.env`, `auth.json`, `servidor.pem` y un archivo normal, y sobre el
   archivo real más grande del inventario de `nov_e` (`sys.dylib`, 181.167.616 bytes):

   | Medida | Original | Corregido |
   |---|---|---|
   | Credenciales abiertas y con huella en el TSV | **3 de 3** | **0** |
   | Archivos y bytes del inventario | 4 · 5,6e-05 MB | igual |
   | Huella del archivo normal | `a321b6d7cba86623` | igual |
   | Memoria máxima al firmar 181 MB | **188,2 MiB** | **19,3 MiB** |
   | Tiempo en ese archivo | 0,20 s | 0,18 s |

   Reproducible: `inventario_original_param.py` (la misma lógica del original con la ruta por
   argumento) y `inventario_corregido.py`, ambos en `auditoria/47/`.

2. **`auditoria/47/registros_sesiones_codex.csv`**: el hueco que nadie había tocado, medido.
   Antes: «nadie los ha leído» + una cifra sin fuente. Después: tabla por día con archivos, bytes y
   formato; 16 días, 267 archivos, 489.788.746 bytes. Solo metadatos: no he abierto ningún
   registro (son conversaciones, y pueden llevar datos personales), ni `auth.json`, que está en
   `~/.codex/` y es un archivo de credenciales.

## Para PHI CORE

- **Ayuda:** «un test usado para elegir deja de ser test» y «varios modelos emparentados que
  coinciden no son prueba independiente» (`codex_oct29_resto` §6); la escala de evidencia en cinco
  estados y la columna «qué no demuestra cada operación» (`codex_dic_a2` §4), que es exactamente lo
  que le falta a `phi_core/CONTRATO.md` para los lenguajes con memoria; y la disciplina de topes de
  gasto con punto de control para agentes (OPS-004).
- **No ayuda:** el contenido de estas zonas (CAMBRA, cine, sueño, presupuestos, olfato) no aporta
  nada a la máquina; son hallazgos de gestión y de disco.

## Lo que no he mirado

- El cuerpo de los 18 informes `codex_*` entero: he leído el índice de secciones de todos y a fondo
  `oct_a`, `oct29_resto`, `nov_b`, `nov_d` (§6), `dic_a2` (§4), `ago_b` (§5) y `HUECOS` completo.
- El contenido de los registros de `~/.codex/sessions` (regla de datos personales) y nada de
  OneDrive.
- Los números de las zonas que tocan OLFUCKTORY, GENESIS, CAMBRA y RESONA: fuera del encargo.
- `KNOWN_DEBT.md`, `Decision_Log.md`, las 21 `AUDITORIA.md` del 22-dic y los 22 ZIP pendientes
  siguen sin leer, como ya declaraba `HUECOS` §3.
