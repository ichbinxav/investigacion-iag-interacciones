from analysis4 import *
t=read('prev/70_v4c_temp');u=read('prev/70_safe_temp')
s=out['Pythia_vs_safe']
print(f"""# WeightLab 4 · Estudio privado
20 de diciembre de 2026

**El objetivo conjunto sigue abierto.** Se lograron archivos de pesos de menos de 2,5 bits por parámetro en dos arquitecturas. Falló la conservación de la perplejidad frente a la mejor referencia local de 4 bits en el análisis principal. El límite exacto equivale a una diferencia media de pérdida inferior a 0,019803 nats. El protocolo, las instrucciones y la demostración se encuentran en CHECK.md.

## Pythia-70M

En 48 ventanas de WikiText-2 de 128 predicciones, se agrega la pérdida de los dos bloques y se exponencia una sola vez. Las referencias GPTQ y WeightLab 3 proceden de los resultados guardados en la ronda anterior. Los demás son experimentos de esta ronda.

| Método | Bits reales | PPL test | PPL extra | PPL conjunta |
|---|---:|---:|---:|---:|""")
for k,label in [('opt','WeightLab 3'),('g4','GPTQ local'),('ref','E8 sin proteger salida'),('safe','E8 con salida protegida'),('v4c','WeightLab 4 C')]:
 a,b=py(k)
 print(f"| {label} | {a['bpw']:.5f} | {np.exp(b[:24].mean()):.3f} | {np.exp(b[24:].mean()):.3f} | {np.exp(b.mean()):.3f} |")
print(f"""
El archivo 70_v4c.bin mide 22 002 487 bytes. La mejora relativa frente a WeightLab 3 fue del 7,52 %. La subida frente a GPTQ fue del 2,43 % con intervalo exploratorio de −0,43 a +5,66 %. Frente a E8 con salida protegida fue del {s['change_pct']:.2f} %. La referencia sin protección falló y no se emplea para declarar éxito.

La variante A sustituyó el cuerpo por E8 con escalas y realimentación. Obtuvo 132,88 en el primer bloque. B añadió una corrección de rango uno dirigida por las activaciones originales y comprimidas y logró 132,75. C cambió también la distribución de bits de vocabulario, combinando los códigos escalares de WeightLab 3 con opciones E8 a distintas tasas, frecuencia suavizada y preservación de la dirección principal de salida. Bajó a 129,52. El mayor salto de esa secuencia se observa al modificar el vocabulario. No se optimizaron conjuntamente todos los componentes.

En una prueba adicional se ajustó un único multiplicador de los logits en validación, usando un paso de Newton y cuatro bytes. La PPL conjunta quedó en {t['ppl']:.3f} para C y {u['ppl']:.3f} para la referencia protegida. No se seleccionó la temperatura sobre el corpus de prueba. Los archivos principales se evalúan sin esta opción.

## Qwen2.5-0.5B

En 8 160 predicciones la PPL aumentó de 23,56 a 132,95 (+464,29 %). El acierto bajó de 39,68 % a 23,15 %. El archivo de 153 165 497 bytes contiene 494 032 768 parámetros y ocupa 2,48025 bits por parámetro con configuración y tokenizador. Es una rama parcial con E8 y codificación de entropía. Se usaron 1 024 tokens de calibración y realimentación solo hasta 2 048 columnas por límites de memoria. El control de 4 bits usaba 2 048 tokens y realimentación también en matrices más anchas. No es una comparación causal aislada de la precisión ni una prueba del método C en Qwen. No se probó en GPU.

## Matrices de modelos mayores

Se cuantizó y decodificó la matriz completa de consultas de la primera capa por grupos de 128 filas, con E8 sin calibración. El error relativo cuadrático se divide por la energía original. Las cifras de cuatro bits se recuperaron de la prueba anterior. Ninguna fila mide el comportamiento lingüístico del modelo entero.

| Modelo | Bits por peso | Bytes | Error 2,5 bits | Error 4 bits |
|---|---:|---:|---:|---:|""")
for m,name in zip(['b7','b32','m47','b72','m141'],['Qwen2.5 7B','Qwen2.5 32B','Mixtral 8×7B','Qwen2.5 72B','Mixtral 8×22B']):
 a=read(m+'/large');b=read(m+'/ref4')
 print(f"| {name} | {a['bpw']:.4f} | {a['bytes']} | {a['nmse']:.3%} | {b['nmse']:.3%} |")
print("""
## Publicación y propiedad industrial

Las ideas generales tienen antecedentes. GPTQv2 (arXiv 2504.02692) utiliza calibración asimétrica, QERA (2410.06040) analiza la reconstrucción del error y EntroPack (2609.34185) combina E8 y codificación entrópica. La solicitud CN121390159A describe escalado, bajo rango y cuantización residual. Los resultados permitirían preparar una nota experimental sobre fallos y asignación del presupuesto. No se ha acreditado prioridad ni ventaja frente a las mejores implementaciones externas. No se hizo un análisis jurídico de reivindicaciones ni de libertad de operación. Conviene mantener los detalles en privado hasta evaluar el eventual depósito con un agente de patentes.

Fuentes consultadas

- https://arxiv.org/abs/2504.02692
- https://arxiv.org/abs/2410.06040
- https://arxiv.org/abs/2609.34185
- https://patents.google.com/patent/CN121390159A/en
- https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_6.html
- https://www.epo.org/en/new-to-patents/is-it-patentable
""")
