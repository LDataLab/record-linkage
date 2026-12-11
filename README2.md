# Record Linkage

## Proyecto final individual

El objetivo de este proyecto es que **modifiques y mejores el pipeline de record linkage** a partir de análisis, experimentación e investigación.

No se trata solo de ejecutar código, sino de:
- proponer mejoras,
- probar alternativas,
- y validar si realmente funcionan mejor.

---

## 1. Estructura del pipeline

El pipeline está organizado en 6 fases:

```
1. BLOQUEO            
    -> record_linkage/src/t01_bloqueo.py
   Reduce el número de pares a comparar

2. SIMILITUD          
    -> record_linkage/src/t02_funciones_comparacion.py
   Define métricas de comparación entre registros
    -> record_linkage/src/t03_comparaciones.py
   Calcula similitud para todos los pares candidatos

3. SCORE           
    -> record_linkage/src/t04_creacion_score.py
   Combina métricas en un score final

4. FILTROS            
    -> record_linkage/src/t05_scores_cercanos.py
   Selecciona los pares más prometedores

5. EMPAREJAMIENTO     
    -> record_linkage/src/t06_grafo.py
   Agrupa registros en componentes conectadas

6. VALIDACIÓN
   Exploración y análisis de resultados
```

El notebook:

```bash
notebooks/t10_record_linkage.ipynb
```

orquesta todo el pipeline.

---

## 2. ¿Qué puedes modificar?

Puedes intervenir en cualquiera de las etapas del pipeline. Algunas ideas:

### Bloqueo
- Probar diferentes estrategias (más estrictas o más laxas)
- Evaluar cómo cambia el número de pares candidatos

### Similitud
- Probar métricas adicionales (ej. Jaro-Winkler, Levenshtein, Jaccard, etc.)
- Incorporar nuevas variables (edad, reglas específicas, etc.)

### Scoring
- Ajustar pesos de las métricas
- Probar diferentes combinaciones

### Filtros
- Experimentar con thresholds (`tau`)
- Cambiar `k` en vecinos cercanos

### Emparejamiento (grafos)
- Comparar métodos (DFS, BFS, DSU)
- Analizar cómo (y si) cambian las componentes

---

## 3. Datos

La base original está en:

```
raw.entidades_rl
```

La base limpia está en:

```
clean.entidades_rl
```

También puedes descargar los datos desde AWS:

```
aws s3 cp s3://egobiernoytp-nlp/entidades.csv data/entidades.csv
```

---

## 4. Análisis y validación

### Explora y analiza los resultados

No basta con correr el pipeline. Es importante **entender qué está pasando en el código**, por lo que tendrás que revisarlo con detalle.

Además de lo que ya está en el notebook, realiza:

- Visualización de:
  - métricas de exploración de datos en NLP
  - distribución de scores
- Identificación de thresholds razonables
- Ejecución del pipeline múltiples veces con distintos parámetros
- Comparación de resultados antes vs después de tus cambios:
  - analiza casos específicos
  - cuestiona resultados
- Análisis de componentes grandes
- Identificación de:
  - falsos positivos
  - falsos negativos
- Documentación de lo aprendido en el notebook y en el código



### Organización

- Mantén tu trabajo ordenado: esto facilita la evaluación y te ayuda a estructurar mejor tus ideas.


---

## 5. Evaluación

Se evaluará:

1. **Calidad del código**  
   (limpio, claro, documentado, ordenado)

2. **Análisis**  
   (evidencia de experimentación)

3. **Resultados**  
   (los cambios tienen sentido)

4. **Documentación**  
   (explicas qué hiciste y por qué)

5. **Historial de commits**  
   (claros, frecuentes y bien descritos)

6. **Los puntos del apartado 4. Análisis y validación**

    No hay una única solución correcta.  
    Lo importante es que **justifiques tus decisiones con evidencia**.


**Sean curiosos.**

---
## 6. Entrega

1. La entrega y evaluación es **individual**. En el repositorio de la clase (`aplicaciones-nlp-pp`), crea una nueva rama:

```
rl_<tu_nombre>
```

2. Genera uno o más notebooks:

```
notebooks/t10_record_linkage_<tu_nombre>.ipynb
```


3. Modificación del código (`src`):

- Trabajarás sobre **tu propia rama**, por lo que puedes modificar directamente el código dentro de `record_linkage/src`.

- No es necesario duplicar la carpeta. Los cambios se revisarán a través del historial de commits y el merge request.

- Mantén el código limpio, ordenado y documentado.

4. Realiza commits claros, por ejemplo:

```
git add notebooks/t10_record_linkage<tu_nombre>.ipynb record_linkage/src/t02_funciones_comparacion.py

git commit -m "Agrega métrica Jaro-Winkler para similitud de nombres"

```

5. Al finalizar, crea un **merge request** hacia la rama:

```
rl
```

- Esto permitirá revisar tus cambios respecto al código original.


El trabajo debe reflejar tus propias decisiones y análisis.

---

Si tienen dudas, escríbanme.

¡Suerte!

E.