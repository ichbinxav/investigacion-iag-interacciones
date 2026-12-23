# WeightLab + Interacciones AI

## Estrategia maestra · 22 de diciembre de 2026

**Responsable:** Xavier Martínez Contero  
**Estado técnico:** WeightLab 27

## 1. La tesis

Construir una capa de eficiencia para IA que determine qué información merece ocupar **bits, tokens, memoria y cómputo**, preservando aquello que cambia la respuesta y comprimiendo o evitando lo redundante.

Son dos motores complementarios:

1. **WeightLab:** comprime y ejecuta los pesos del modelo.
2. **Interacciones AI:** reduce contexto, memoria, caché y tokens por consulta.

La visión conjunta es decidir, para cada despliegue y eventualmente cada consulta, qué evidencia recuperar, qué partes del modelo necesitan precisión y qué datos mantener en caché.

## 2. WeightLab

WeightLab toma pesos BF16/FP16 o un checkpoint cuantizado y genera un archivo comprimido, tablas e índices, correcciones, un decodificador/runtime y un informe de calidad y coste.

Hay que separar:

- **bits almacenados:** disco, incluidos metadatos;
- **bits residentes:** RAM/VRAM simultánea;
- **bits activos:** precisión o tráfico medio por consulta.

Objetivos:

- próximo: 7B completo alrededor de **3 bits físicos**, con <2 % de degradación frente a 4 bits fuerte;
- siguiente: 2,75 bits con <3 %;
- avanzado: 2,5 bits con <5 %;
- moonshot: 2,5 bits con <2 % y ahorro neto real.

## 3. Matemáticas

Sea el peso original `W`, su representación `Q` y el error `E=W-Q`. El objetivo no es solo minimizar error de pesos, sino pérdida lingüística bajo un presupuesto físico:

\[
\min_{Q,R,b}\;\mathbb E_x[\mathcal L(f_{Q,R}(x),f_W(x))]+\lambda B(Q,R,b),
\]

donde `R` son correcciones y `B` incluye códigos, escalas, tablas, índices y metadatos.

Localmente:

\[
\Delta\mathcal L\approx g^TE+\frac12E^THE.
\]

La diagonal de `H` mide sensibilidad individual. Los términos cruzados `E_iH_{ij}E_j` son interacciones: dos errores pueden amplificarse o cancelarse. Esto permite repartir bits o diseñar correcciones conjuntamente. La idea amplia tiene antecedentes; la diferenciación debe estar en el mecanismo y su validación.

Familias investigadas:

- precisión mixta por grupo, fila, matriz o bloque;
- Fisher, gradientes, Hessiano y KL para medir sensibilidad;
- rotaciones Hadamard para redistribuir outliers;
- cuantización vectorial y retículos E8;
- trellis y búsqueda estructurada;
- propagación y cancelación de error;
- residuos de bajo rango `W≈Q+UVᵀ`;
- diccionarios compartidos de correcciones;
- codificación entrópica;
- protección selectiva de bloques sensibles;
- destilación del comprimido respecto al original.

## 4. Interacciones AI

Interacciones considera que los fragmentos de contexto pueden ser redundantes, complementarios o contradictorios. Busca un subconjunto `S` suficiente:

\[
\min_S\; tokens(S)+\alpha\,riesgo(S,q)+\beta\,costeSelector(S,q).
\]

Módulos previstos:

- selección de contexto RAG;
- compresión de conversaciones;
- memoria episódica y semántica de agentes;
- gestión de caché y reutilización;
- evidencia mínima suficiente;
- expansión o reintento si falta confianza;
- contabilidad económica del propio selector.

Los resultados históricos comunicados para LXII incluyen −50,80 % de tokens de entrada, −42,55 % de CPU acumulada y 99,53 % de evidencia conservada en 5.076 preguntas. La prueba generativa fue de 150 preguntas con FLAN-T5-Small. Son resultados internos, con exactitud general limitada y sin auditoría independiente: prueban una dirección, no un producto listo.

## 5. Producto unificado

1. Analizar consulta, tarea, dificultad y riesgo.
2. Seleccionar contexto y memoria mínimos.
3. Estimar qué bloques o correcciones de precisión necesita el modelo.
4. Ejecutar una base comprimida y activar solo lo necesario.
5. Medir confianza y ampliar contexto o precisión si hace falta.

El hueco potencialmente diferenciable es optimizar conjuntamente contexto, circuitos de pesos, paquetes residuales, memoria/caché y coste total por respuesta.

## 6. Aplicaciones

### Más próximas

1. Compresión de la proyección de salida de LLMs.
2. Checkpoints de 3 bits para modelos 7B.
3. Optimización de contexto RAG.
4. Memoria eficiente para agentes.
5. Benchmarking de tamaño, calidad, latencia y coste.

### Posteriores

- IA privada y on-premise con menos GPU;
- modelos locales en portátil, móvil y edge;
- mayor batch y concurrencia;
- distribución de modelos más pequeña;
- asistentes de contexto largo;
- modelos científicos, de visión, audio o biología;
- optimización de modelos internos de OLFUCKTORY;
- selección dinámica entre modelos y precisiones;
- licencias a proveedores de inferencia y hardware.

Son oportunidades; salvo donde se indica, no están demostradas.

## 7. Estado real

### Pythia-70M

- WL25: 2,494 bits y +6,20 % de PPL frente a su control histórico.
- La recomposición conjunta empeoró a +30,38 %: no funciona en su forma actual.
- WL26: 3,483 bits con +1,53 % histórico y +1,46 % en muestra externa larga frente a control interno de 3,983 bits.
- A unos 3 bits, el deterioro seguía en torno al 4–5 %.

### Qwen2.5-7B-Instruct

Modelo de 7.615.616.512 parámetros; ensayo interno de 144 predicciones reservadas y 96 de calibración.

| Configuración | Bits | PPL | Aciertos /144 |
|---|---:|---:|---:|
| BF16 | 16,000 | 71,90 | 37 |
| GPTQ Int4 oficial | 5,857 | 76,89 | 36 |
| AWQ oficial | 5,852 | 93,88 | 35 |
| WL27 completo | 2,971 | 102,49 | 37 |
| WL27, cinco bloques protegidos | 3,402 | 82,24 | 33 |

El modelo completo a 2,971 bits conserva los aciertos agregados de BF16 en esa muestra, pero su PPL es 33,3 % peor que GPTQ: no es competitivo aún.

### Resultado más prometedor

Sustituir solo la proyección final de GPTQ por la salida WeightLab:

- reduce 723.805.616 bytes de pesos;
- recorta aproximadamente 12,98 % del checkpoint;
- aumenta PPL solo 0,72 %;
- conserva sus 36 aciertos observados;
- fue exportado y releído para comprobar métricas.

Es la entrada comercial más cercana, pero fue seleccionada tras explorar variantes y necesita réplica preregistrada en datos externos y tareas reales.

## 8. Qué tenemos y qué falta

### Tenemos

- 27 iteraciones documentadas;
- códecs, evaluadores y reconstrucción;
- pesos y salidas exportados;
- contabilidad física de bits;
- auditoría de capas contra Transformers;
- un resultado estrecho prometedor en Qwen GPTQ;
- bancos experimentales de contexto;
- archivos e históricos recuperables.

### Falta

- 7B completo a ~3 bits y <2 %;
- 2,5 bits y <2 %;
- comparación a igual tamaño con IQ3/QTIP;
- kernel GPU competitivo;
- ahorro de VRAM, energía, latencia o factura demostrado;
- evaluación amplia de tareas;
- réplica independiente;
- conclusión de patentabilidad;
- producto empaquetado para clientes.

## 9. Roadmap

### Fase 1 · Evidencia comercial estrecha

Congelar la salida GPTQ, evaluarla en datos nuevos y tareas, exportar un checkpoint y medir VRAM, latencia, tokens/s y coste del decodificador.

### Fase 2 · Modelo completo

Partir del original; recorrer 3,5→3,25→3,0→2,75; ablar cada ingrediente a igual tamaño; proteger por pérdida lingüística; comparar con IQ3, QTIP, GPTQ y AWQ; exportar y releer el archivo completo con todos los metadatos.

### Fase 3 · Runtime

Crear kernels GPU que consuman directamente el formato y medir memoria, ancho de banda, batch, energía y coste por millón de tokens.

### Fase 4 · Unificación

Router de contexto y precisión, recuperación progresiva, políticas de caché y optimización del coste total.

## 10. Estrategia comercial

La entrada sensata es modular:

1. Auditar el modelo de un cliente.
2. Comprimir una parte concreta —inicialmente la salida— con prueba A/B.
3. Piloto condicionado a calidad y ahorro.
4. Licencia de SDK/runtime por modelo, GPU, tokens o ahorro.
5. Expandir a modelo completo y contexto.

Clientes potenciales: proveedores de inferencia, empresas con LLM privado, fabricantes de modelos y aceleradores, plataformas RAG/agentes y laboratorios científicos.

## 11. Propiedad intelectual

Ya existen asignación de precisión por interacción entre capas, cuantización dinámica, checkpoints anidados y correcciones residuales. La posible IP debe concentrarse en mecanismos concretos:

- co-cuantización de grupos cuyos errores se cancelan;
- diccionario residual compartido bajo presupuesto físico exacto;
- correcciones condicionadas por consulta;
- optimización conjunta de tokens, caché y precisión;
- formato y kernel con ahorro neto.

Hace falta un mapa formal de antecedentes y reivindicaciones antes de divulgar detalles patentables.

## 12. Diagnóstico

Todavía no es una ruptura demostrada. Es un programa serio de investigación aplicada, con código, experimentos negativos conservados y un primer resultado estrecho potencialmente comercial.

La promesa inmediata defendible es **reducir partes costosas de modelos cuantizados conservando calidad**. La meta siguiente es **un 7B completo alrededor de 3 bits comparable a 4 bits**. La visión grande es **optimizar conjuntamente pesos, contexto, memoria y cómputo para cada respuesta**.

Si el ahorro neto se demuestra de forma repetible, puede tener valor horizontal para mucha infraestructura de IA. Hoy ese impacto es una posibilidad, no una conclusión probada.
