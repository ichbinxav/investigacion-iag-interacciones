# WeightLab · Cancelación de errores en la proyección final
Estudio privado en Pythia-70M. Se reutilizan dos modelos ya comprimidos del proyecto. V4C es el control previo de WeightLab 4. C124 es una variante de WeightLab 6 con diferente reparto de bits entre las tablas de entrada y salida. No son dos arquitecturas independientes. Ver NOTICE.txt y LICENSE-Pythia.

## Estimador
X contiene los estados finales del modelo comprimido e Y los del original. W y R son sus matrices de vocabulario, con el orden alineado. Sea Π el centrado sobre el vocabulario. Restar una constante común a todas las puntuaciones de una posición no altera la distribución softmax. Definimos E=(XWᵀ−YRᵀ)Π. Se busca una matriz B de rango como máximo r que minimice

    ||E + XB||²_F + λ||B||²_F .

Si LLᵀ=XᵀX+λI y M=−L⁻¹XᵀE, al completar cuadrados el objetivo se convierte en ||LᵀB−M||²_F más una constante. Como L es invertible, la transformación conserva el rango. Por Eckart–Young, B=L⁻ᵀ M_r con M_r la aproximación SVD truncada. Las tres direcciones del primer modelo y las dos del segundo se obtienen de la matriz de Gram. λ es 0,12 veces la media de la diagonal de XᵀX. La garantía vale antes del redondeo, sobre calibración y para error cuadrático regularizado. No implica una cota sobre la perplejidad fuera de muestra.

Para la corrección C=XB, el cuadrado del error baja si y solo si 2⟨E,C⟩+||C||²<0. El registro sign.log mide los dos términos tras centrar en cada posición. La comparación con el signo inverso se hizo en 512 posiciones del bloque new de WikiText-2. El control zero corresponde al formato reempaquetado con menor precisión y sin corrección. base corresponde a V4C intacto. Los cambios porcentuales del registro se refieren a zero. La corrección head reemplaza Y por X durante el ajuste, aislando el error del cabezal. La variante upstream solo modela la contribución de los estados. Las puntuaciones de fit6.log son fracciones de energía en el problema transformado, no ganancias de calidad.

## Presupuesto e inferencia
Se almacena una vez el vector compartido repetido en 50 bloques. Los coeficientes protegidos se convierten de FP32 a FP16 en V4C y a los 24 bits altos del FP32 en C124. Los factores se almacenan en FP16 y en enteros de 8 bits con escalas FP16 por bloque. Los dos formatos tienen lectores específicos. El cómputo de bits incluye cada archivo binario completo dividido por 70 426 624 parámetros, excluye lector común, tokenizador, activaciones y memoria de trabajo. Se decodifican bloques en CPU. No hay prueba de aceleración ni de consumo de GPU.
 
## Pruebas y límites
Calibración en 12 ventanas de 128 predicciones de validación WikiText-2. Desarrollo en otras ocho ventanas. En V4C se compararon factores 0,5 y 1 con tres objetivos. El ensayo por fila de rowfit.py añade un ajuste sobre la proyección estable y la pendiente de cada palabra. Sus resultados de desarrollo en evalrow.log no superan al factor conjunto de rango 3. La prueba principal hold consta de 63 ventanas de 128 predicciones intercaladas entre las 64 ventanas previas del archivo de test. Las puntuaciones safe, v4c y c124 de hold proceden de los controles congelados de WeightLab 6. baseline.py permite recalcularlas. GPTQ es la versión local. El lector de los modelos utiliza el orden de vocabulario correspondiente. Los intervalos usan 20 000 remuestreos pareados por ventana, sin corrección por búsqueda o dependencia entre documentos. La exploración del signo en C124 fue posterior a conocer la prueba positiva y requiere confirmación sobre nuevos datos. Ni la calibración ni el segundo modelo son réplicas externas.
 
## Antecedentes para revisión
- QEP https://arxiv.org/abs/2504.09629
- Align, Then Correct https://arxiv.org/abs/2610.08164
- Garantías y límites de la compensación https://arxiv.org/abs/2610.16020
- ResCom https://arxiv.org/abs/2610.35955
- CN121390159A https://patents.google.com/patent/CN121390159A/en
- WO2020003043A1 https://patents.google.com/patent/WO2020003043A1/en

Coinciden en partes del enfoque. La búsqueda preliminar no acredita novedad, infracción, estado jurídico ni libertad de operación.
