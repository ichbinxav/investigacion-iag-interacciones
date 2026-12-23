# Registro de hipótesis y continuación

| Pregunta | Estado | Motivo y decisión |
|---|---|---|
| ¿Bastan 2,5 bits con estas variantes? | Refutada en las pruebas realizadas | La degradación supera el umbral en las tres comparaciones nuevas. No extrapolar a otros diseños. |
| ¿Dos ganancias continuas reducen el error local respecto a una? | Demostrado matemáticamente | La diferencia es una forma cuadrática positiva en la diferencia entre las ganancias óptimas. IP7.md. |
| ¿La reducción local basta para preservar la función? | Refutada como regla general para estos datos | A pesar de reducir errores locales el beneficio de PPL no se distingue de cero en 1B. |
| ¿Queda una asignación mejor entre las opciones de salida de 70M? | Resuelto para las tablas finitas | Diez rondas y 350 exclusiones estrictas. No repetir con la misma función y menú. |
| ¿Los ajustes admiten un modo global dominante? | Evidencia débil | Alineamiento parcial en la comparación de permutaciones. Los primeros cuatro modos de la rama MLP de 1B representan el 31,14 %. |
| ¿La segunda estrategia de Qwen supera a la inicial? | Validada en una muestra, exploratoria | Medir otra partición y separar sus tres cambios. |
| ¿El lector directo coincide en generación y ahorra RAM? | Validado en una prueba corta | Coincide en 36 tokens, con menor memoria y menor velocidad. |
| ¿Se demuestra un avance patentable o superioridad industrial? | Inconcluso | Sin ventaja de calidad suficiente, comparación industrial completa ni análisis jurídico por reivindicación. |
| ¿Hay confirmación externa? | Pendiente | Personal distinto debe replicar el certificado y los modelos en un entorno independiente. |

El archivo de métricas principal es py/comparativa7.json. Los controles en py/preregistro.md fueron una decisión de diseño interna, sin registro público. El protocolo adicional de Qwen apareció después de la prueba sin calibración. En las comparaciones de coste variable se reutilizaron tablas antiguas. Los registros de fallos de memoria constan en la documentación. Los procesos interrumpidos no se cuentan como repeticiones de calidad.

La línea de trabajo prospectiva más informativa es cambiar los estados internos con un presupuesto fijado, volver a resolver la salida y contrastar el error residual en otro corpus. La prioridad industrial es probar decodificación por teselas y medir la penalización de latencia con una implementación de referencia en el mismo hardware. Antes de compartir artefactos, revisar propiedad intelectual e inventores humanos con un profesional.
