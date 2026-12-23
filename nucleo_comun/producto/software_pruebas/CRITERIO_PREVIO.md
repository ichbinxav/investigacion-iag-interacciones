# Escrito antes de medir (23-12-2026)
Banco: pruebas reales de `sympy.ntheory` 1.14 que duran 0,1 s o menos; cambios SINTÉTICOS de una función (mitad neutros, mitad con posible fallo), aplicados en memoria.
Respuesta exigida: el vector aprobado/suspenso de todas las pruebas. Segunda respuesta: solo «¿hay algún suspenso?».
Rivales: todo; selección por archivo; selección dinámica por función (la fuerte y habitual, tipo testmon); por línea, sin cobrarle su registro (ideal, a su favor).
Método a prueba («corte por valores»): se guardan entradas y salidas simples de cada función; al cambiar f se repite solo f con esas entradas; si coincide todo lo que usó una prueba, esa prueba no se ejecuta. Presupuesto de repetición por prueba = su duración conocida; si se agota, se ejecuta la prueba.
Medida: segundos de pruebas + repetición + sobrecoste del registro (cociente medido, aplicado a lo que se ejecuta, también al rival por función).
Éxito: 50 % menos segundos que la selección por función en el examen, con CERO veredictos equivocados. Parcial: entre 10 % y 50 %. Fracaso: menos de 10 % o algún veredicto equivocado.
Desarrollo: 8 cambios, semilla 0. Examen: 30 cambios, semilla 1, en funciones no usadas en desarrollo. El examen se lanza una vez.
Contraejemplo buscado: si no se vacían las memorias intermedias entre pruebas, el registro de dependencias pierde dependencias y la selección deja de ser segura.
