# UD2.1 — Simulación de réplicas de bloques (HDFS, modo didáctico)

## Qué hay en este ZIP

- `README.md` → este fichero.
- `simular_replicas.py` → simulador sencillo de distribución de bloques y réplicas. **No necesita un clúster real de Hadoop/HDFS**; sirve para razonar sobre el mismo concepto.

## Escenario

Imagina que tenemos un archivo de **400 MiB** que se almacena en un sistema de ficheros distribuido con estas reglas:

- Tamaño de bloque: **128 MiB**.
- Factor de réplicas: **3** (cada bloque se copia 3 veces en nodos distintos).
- Nodos disponibles: **N1, N2, N3, N4**.

El simulador parte el archivo en 4 bloques: tres de 128 MiB y uno de 16 MiB (la cola del último bloque).

## Antes de ejecutar

1. Abre una terminal en la carpeta donde hayas descomprimido el ZIP.
2. Sin ejecutar el programa, responde en tu cuaderno:

   **¿Cuántos bloques tendrá el archivo?**

   4 bloques: 3 de 128 MiB y 1 de 16 MiB (⌈400 / 128⌉ = 4).

   **¿Cuánto espacio en bruto (raw) ocuparán todas las réplicas juntas?**

   El espacio lógico es 400 MiB y con factor de replicación 3:

   400 MiB × 3 = **1200 MiB** (≈ 1,17 GiB)

   Detalle: 3 × 128 × 3 = 1152 MiB, más 16 × 3 = 48 MiB, que da 1200 MiB.

   Un último bloque de 16 MiB ocupa solo 16 MiB reales, no 128. En sistemas como HDFS el tamaño de bloque es un máximo, no una reserva fija.

   **¿Qué crees que pasará si falla N1?**

   Con 4 nodos y 3 réplicas por bloque, cada bloque está ausente de exactamente un nodo. Si cae N1:

   - Los bloques que tenían una réplica en N1 pasan a tener 2 réplicas vivas (sub-replicados).
   - Los bloques que no estaban en N1 no se ven afectados.
   - **No se pierde ningún dato**: todos los bloques conservan al menos 2 copias y el archivo sigue siendo reconstruible.
   - En un HDFS real, el sistema detectaría el fallo y re-replicaría los bloques afectados al nodo vivo que no los tenía, para volver a 3 copias.

   **¿Qué crees que pasará si fallan N1, N2 y N3 a la vez?**

   Solo queda vivo N4. Como cada bloque falta en un único nodo:

   - Si un bloque **sí** tiene réplica en N4, sobrevive con **una sola copia** (en riesgo extremo).
   - Si el nodo que **no** tiene el bloque es N4, sus 3 réplicas estaban en N1, N2 y N3: ese bloque **se pierde por completo**.
   - Basta con que se pierda un bloque para que el archivo completo **no sea reconstruible**.
   - Regla general: con factor de replicación 3 se toleran hasta **2 fallos simultáneos** sin pérdida de datos; un tercer fallo ya puede destruir bloques.
   - Predicción: el resultado depende de cómo reparta el simulador las réplicas; si al menos un bloque no está en N4, el archivo se pierde.

## Cómo ejecutar

Requiere Python 3 (cualquier versión reciente). Desde la carpeta del ZIP:

```bash
python3 simular_replicas.py
```

Muestra el estado sano: todos los nodos vivos y cada bloque con sus 3 réplicas.

## Comprobar fallos de nodos

Prueba estos dos casos y compara con tu predicción:

```bash
python3 simular_replicas.py N1
python3 simular_replicas.py N1 N2 N3
```

El programa indica, bloque a bloque, qué réplicas siguen vivas y si el archivo completo sigue siendo reconstruible.

## Resultados observados

### Caso 1: falla N1

```text
$ python3 simular_replicas.py N1
Nodos caídos: ['N1']
Nodos vivos:  ['N2', 'N3', 'N4']

B1 (128 MiB)  réplicas=['N1', 'N2', 'N3']  vivas=['N2', 'N3']  -> OK
B2 (128 MiB)  réplicas=['N2', 'N3', 'N4']  vivas=['N2', 'N3', 'N4']  -> OK
B3 (128 MiB)  réplicas=['N3', 'N4', 'N1']  vivas=['N3', 'N4']  -> OK
B4 (16 MiB)  réplicas=['N4', 'N1', 'N2']  vivas=['N4', 'N2']  -> OK

Resultado: archivo reconstruible (cada bloque tiene al menos una réplica viva).
```

**Análisis:**

- N1 guardaba réplicas de B1, B3 y B4, que quedan con 2 copias vivas (sub-replicados).
- B2 no estaba en N1, así que conserva sus 3 copias.
- Ningún bloque se pierde: el archivo sigue siendo reconstruible.
- La predicción era correcta.

### Caso 2: fallan N1, N2 y N3

```text
$ python3 simular_replicas.py N1 N2 N3
Nodos caídos: ['N1', 'N2', 'N3']
Nodos vivos:  ['N4']

B1 (128 MiB)  réplicas=['N1', 'N2', 'N3']  vivas=[]  -> PERDIDO
B2 (128 MiB)  réplicas=['N2', 'N3', 'N4']  vivas=['N4']  -> OK
B3 (128 MiB)  réplicas=['N3', 'N4', 'N1']  vivas=['N4']  -> OK
B4 (16 MiB)  réplicas=['N4', 'N1', 'N2']  vivas=['N4']  -> OK

Resultado: archivo NO reconstruible (algún bloque no tiene réplicas vivas).
```

**Análisis:**

- B1 tenía sus 3 réplicas exactamente en N1, N2 y N3, así que **se pierde por completo**.
- B2, B3 y B4 sobreviven, pero con **una única copia** en N4.
- Basta un solo bloque perdido para que el archivo completo sea irrecuperable.
- La predicción era correcta: el resultado dependía del reparto, y B1 era el bloque ausente de N4.

### Patrón de reparto observado

El simulador coloca las réplicas de forma **circular (round-robin)**:

| Bloque | Réplicas        | Nodo que NO lo tiene |
|--------|-----------------|----------------------|
| B1     | N1, N2, N3      | N4                   |
| B2     | N2, N3, N4      | N1                   |
| B3     | N3, N4, N1      | N2                   |
| B4     | N4, N1, N2      | N3                   |

Cada bloque falta exactamente en un nodo, y ese nodo es distinto para cada bloque. Por eso:

- Con **1 fallo** nunca se pierde nada: ningún bloque está solo en un nodo.
- Con **3 fallos** el resultado depende de cuál sobreviva. Si sobrevive N4, se pierde B1; si sobreviviera N1, se perdería B2; y así sucesivamente. **Siempre se pierde exactamente un bloque**, porque cada nodo es el "ausente" de un bloque distinto.

## Reglas clave que ilustra el simulador

- Un bloque se considera perdido solo si **ninguna** de sus réplicas está viva.
- El archivo se considera perdido si **algún bloque** está perdido.
- Por eso HDFS reparte las réplicas entre racks/nodos: aguantar fallos sin perder datos.

## Conclusiones

- Con factor de replicación 3 se toleran **hasta 2 fallos simultáneos** sin pérdida de datos.
- Un tercer fallo ya puede destruir bloques, como ha mostrado el caso 2.
- Un clúster real de HDFS **re-replicaría** los bloques sub-replicados tras el primer fallo, reduciendo la ventana de riesgo. Este simulador no modela esa recuperación.

## Nota importante

Esto es una **simulación didáctica**, no un clúster HDFS real. No necesitas Hadoop, Java, claves SSH ni Docker.