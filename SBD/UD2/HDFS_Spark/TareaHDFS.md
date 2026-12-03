# Práctica 1 (hoy): almacenamiento y ciclo de vida de archivos en HDFS con Amazon EMR

## Objetivo

Cada alumno crea **su propio clúster EMR** en su cuenta de AWS Academy Learner Lab y opera HDFS desde su terminal. El profesor puede proyectar una demostración, pero **no crea ni opera el clúster por ti**: tú lo preparas, lo usas y lo apagas.

Practicarás el ciclo de vida de un archivo: copiarlo al nodo primario, cargarlo en HDFS, listarlo, inspeccionarlo, copiarlo, moverlo, descargarlo, comprobar su integridad y borrarlo. También observarás sus bloques y réplicas.

**Hoy no se envían EMR Steps ni trabajos, no se ejecutan cálculos con Spark y no se utiliza `spark-submit`.**

## 1. Antes de crear nada

Comprueba:

- [ ] Has iniciado **Start Lab** y queda crédito.
- [ ] Estás en **`us-east-1`**.
- [ ] Tienes `labsuser.pem` descargado desde **AWS Details** o disponible en CloudShell.
- [ ] No tienes otras instancias EC2 encendidas: el límite es **9 instancias** y **32 vCPU**; llegar a 20 desactiva la cuenta y borra los recursos.
- [ ] Tienes localizado `airline_passenger_satisfaction.parquet` en `ud02-almacenamiento-ingesta/05-recursos/`.

## 2. Crear tu clúster

1. Abre **EMR on EC2** y pulsa **Create cluster**.
2. Nombre: `sbd-hdfs-<tus-iniciales>`.
3. **Applications:** selecciona **Hadoop** únicamente. No selecciones Spark para esta práctica.
4. **Instance groups:** usa **`m4.large`** en todos los grupos:
   - **Primary:** 1 instancia.
   - **Core:** 2 instancias.
   - **Task:** 0.
   - Total: 3 instancias y 6 vCPU.
5. **EC2 key pair:** `vockey`.
6. **Service role:** `EMR_DefaultRole`. **Instance profile:** `EMR_EC2_DefaultRole`.
7. Si la creación falla por los logs, desmarca **Publish cluster-specific logs to Amazon S3**.
8. Pulsa **Create cluster** y espera a **Waiting**. Tarda varios minutos: **mientras aprovisiona, puedes hacer la simulación de la clase**.

> La selección de aplicaciones no se puede cambiar después. Para Spark necesitarás otro clúster, creado con Spark seleccionado.

## 3. Conectar y preparar el archivo

En **CloudShell** (`us-east-1`), la clave ya está disponible:

```bash
chmod 400 ~/.ssh/labsuser.pem
scp -i ~/.ssh/labsuser.pem <ruta-local>/airline_passenger_satisfaction.parquet \
  hadoop@<DNS-publico-de-tu-primario>:/home/hadoop/
ssh -i ~/.ssh/labsuser.pem hadoop@<DNS-publico-de-tu-primario>
```

El usuario del nodo primario es **`hadoop`**. Comprueba el archivo:

```bash
ls -lh /home/hadoop/airline_passenger_satisfaction.parquet
```

## 4. Cargar el archivo en HDFS

Usa un directorio con tus iniciales para no mezclarlo con otros:

```bash
hdfs dfs -mkdir -p /user/hadoop/practica-hdfs-<iniciales>
hdfs dfs -put /home/hadoop/airline_passenger_satisfaction.parquet \
  /user/hadoop/practica-hdfs-<iniciales>/
hdfs dfs -ls -h /user/hadoop/practica-hdfs-<iniciales>
hdfs dfs -stat '%n | %b bytes | %y' \
  /user/hadoop/practica-hdfs-<iniciales>/airline_passenger_satisfaction.parquet
hdfs dfs -du -h /user/hadoop/practica-hdfs-<iniciales>
```

No confundas el disco local de Linux (`ls`) con HDFS (`hdfs dfs -ls`).

## 5. Bloques, réplicas y ubicaciones

Con dos nodos core, solicita dos réplicas para este archivo y espera a que HDFS las coloque:

```bash
hdfs dfs -setrep -w 2 \
  /user/hadoop/practica-hdfs-<iniciales>/airline_passenger_satisfaction.parquet
```

Consulta **en solo lectura**:

```bash
hdfs fsck /user/hadoop/practica-hdfs-<iniciales>/airline_passenger_satisfaction.parquet \
  -files -blocks -locations
```

Identifica:

- Número de bloques lógicos y tamaño.
- Factor de replicación observado.
- Nodos donde está cada réplica.

El Parquet ocupa unos **2,1 MiB**: con un bloque de 128 MiB cabe en **un único bloque**. Compruébalo en la salida; no inventes réplicas ni ubicaciones. El archivo de 400 MiB del simulador sí tiene **cuatro bloques**: esa es la diferencia entre el modelo de papel y este archivo pequeño.

## 6. Copiar, mover y descargar

```bash
hdfs dfs -cp \
  /user/hadoop/practica-hdfs-<iniciales>/airline_passenger_satisfaction.parquet \
  /user/hadoop/practica-hdfs-<iniciales>/copia.parquet
hdfs dfs -mv \
  /user/hadoop/practica-hdfs-<iniciales>/copia.parquet \
  /user/hadoop/practica-hdfs-<iniciales>/copia-movida.parquet
mkdir -p /home/hadoop/descargas
hdfs dfs -get \
  /user/hadoop/practica-hdfs-<iniciales>/airline_passenger_satisfaction.parquet \
  /home/hadoop/descargas/
sha256sum /home/hadoop/airline_passenger_satisfaction.parquet \
  /home/hadoop/descargas/airline_passenger_satisfaction.parquet
```

Las dos huellas deben coincidir. Parquet es binario: no uses `cat` para volcarlo entero.

## 7. Evidencias y cierre

Guarda:

1. `hdfs dfs -ls -h` tras la carga.
2. `hdfs fsck ... -files -blocks -locations` y su interpretación.
3. Los listados de copia y movimiento.
4. Las dos huellas SHA-256.

Después, borra tu directorio y los archivos locales:

```bash
hdfs dfs -rm -r /user/hadoop/practica-hdfs-<iniciales>
rm -f /home/hadoop/airline_passenger_satisfaction.parquet
rm -rf /home/hadoop/descargas
```

Y, sin dejarlo para el final:

1. `exit` para cerrar SSH.
2. En EMR, **Terminate** tu clúster y espera a `Terminated`.
3. Comprueba en EC2 que no quedan instancias ni volúmenes EBS.
4. Pulsa **End Lab**.

> HDFS es efímero: al terminar el clúster se pierden sus datos. Guarda antes las evidencias.

## 8. Si algo falla

- **No aparece `Waiting`:** revisa la consola de EMR y los límites; no crees un segundo clúster.
- **SSH rechazado:** comprueba que usas `hadoop@`, la clave `vockey` y el DNS del primario.
- **`setrep` no termina:** registra la salida y avisa; no añadas nodos.
- **Sin crédito o permisos:** documenta la incidencia y apóyate en la demostración; no inventes resultados.

Evaluación: [`UD2_Rubrica_Practica_HDFS_EMR.md`](../../../04-evaluacion/UD2_Rubrica_Practica_HDFS_EMR.md). La nota combina práctica (7), cuestionario (2) y observación en aula (1).

---

# Práctica 2 (sesión posterior): HDFS y Spark en EMR, con tu propia cuenta

> **No se hace en la sesión de hoy.** Esta parte se trabaja cuando el profesor la anuncie. Aquí sí se crea un clúster por alumno y sí se ejecuta un cálculo con Spark. Hasta entonces, no crees recursos ni lances `spark-submit`.

Cada alumno trabaja con su propia cuenta de AWS Academy Learner Lab. Se crea **un clúster por alumno**, con la aplicación **Spark** seleccionada al crearlo: las aplicaciones de EMR no se pueden añadir después.

Evaluación: [`UD2_Rubrica_Practica_HDFS_EMR.md`](../../../04-evaluacion/UD2_Rubrica_Practica_HDFS_EMR.md). La nota combina práctica (7), cuestionario (2) y observación en aula (1).

## Límites del laboratorio que debes respetar

| Recurso | Límite |
|---|---|
| Instancias EC2 simultáneas | 9 por región |
| vCPU simultáneas | 32 por región |
| Instancias simultáneas (aviso grave) | 20: desactiva la cuenta y borra los recursos |
| Volumen EBS | 100 GB; `gp2`, `gp3` o `sc1` |
| Tipos de instancia | `nano`, `micro`, `small`, `medium`, `large`; `m4.large` es la recomendación del laboratorio |
| Región | `us-east-1` o `us-west-2`; `vockey` solo existe en `us-east-1` |

Con 3 instancias `m4.large` usas 6 vCPU: queda margen, pero no dejes otros recursos encendidos.

## 1. Crear el clúster con Spark

1. Inicia el laboratorio y abre la consola de **EMR on EC2**.
2. **Create cluster** y asigna un nombre, por ejemplo `sbd-hdfs-spark`.
3. En **Applications**, selecciona **Spark**. Hadoop/HDFS se instala con él.
4. En **Instance groups**, usa **`m4.large`** en todos los grupos. Configuración mínima:
   - **Primary:** 1 instancia.
   - **Core:** 1 instancia.
   - **Task:** 1 instancia (opcional; no almacena HDFS).
   - Total: 2 o 3 instancias.
5. En **Security configuration and permissions**:
   - **EC2 key pair:** `vockey`.
   - **Service role:** `EMR_DefaultRole`.
   - **IAM role for instance profile:** `EMR_EC2_DefaultRole`.
6. Si la creación falla por los logs en S3, desmarca **Publish cluster-specific logs to Amazon S3**.
7. Crea el clúster y espera a **Waiting**. Con 1 nodo core, la replicación de HDFS será **1**; si necesitas dos réplicas, usa 2 nodos core y ningún task.

> **El clúster no sobrevive al final de la sesión.** Al terminar el laboratorio, sus instancias se detienen y EMR no puede reanudarse. Guarda lo que necesites en S3 antes de cerrar.

## 2. Conectar y preparar el archivo

En **CloudShell** (`us-east-1`), la clave ya está disponible:

```bash
chmod 400 ~/.ssh/labsuser.pem
scp -i ~/.ssh/labsuser.pem \
  <ruta-local>/airline_passenger_satisfaction.parquet \
  hadoop@<DNS-publico-nodo-principal>:/home/hadoop/
ssh -i ~/.ssh/labsuser.pem hadoop@<DNS-publico-nodo-principal>
```

El usuario de conexión del nodo primario es **`hadoop`**. Comprueba las versiones incluidas por EMR; no instales PySpark:

```bash
spark-submit --version
```

## 3. Cargar el archivo en HDFS

```bash
hdfs dfs -mkdir -p /user/hadoop/practica-spark
hdfs dfs -put /home/hadoop/airline_passenger_satisfaction.parquet \
  /user/hadoop/practica-spark/
hdfs dfs -ls -h /user/hadoop/practica-spark
hdfs fsck /user/hadoop/practica-spark/airline_passenger_satisfaction.parquet \
  -files -blocks -locations
```

Observa el bloque y sus réplicas reales. Con un solo nodo core verás **una**; es una diferencia esperada frente al modelo de tres réplicas de la simulación.

## 4. Leer el Parquet con Spark

Crea `pruebaSpark.py` en el nodo primario:

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("LeerParquet").getOrCreate()

df = spark.read.parquet(
    "hdfs:///user/hadoop/practica-spark/airline_passenger_satisfaction.parquet"
)

df.printSchema()
print("Filas:", df.count())
df.show(5)
```

`printSchema()` solo muestra metadatos, pero **`count()` y `show()` son acciones**: lanzan trabajos Spark y leen datos de forma distribuida. Aquí empieza el cálculo, que no formaba parte de la práctica de almacenamiento.

Ejecuta:

```bash
spark-submit pruebaSpark.py
```

Debes ver el esquema, el número de filas y cinco filas. Si aparece un error de ruta, compruébala antes con `hdfs dfs -ls`; no reinstales Spark.

## 5. Conservar resultados y cerrar

HDFS y el clúster son efímeros. Si necesitas conservar la salida, escríbela en S3 con el rol del clúster (sin credenciales manuales):

```python
df.write.mode("overwrite").parquet("s3://<bucket-autorizado>/sbd/spark-salida/")
```

Después, sin dejarlo para el final:

1. `exit` para cerrar SSH.
2. En EMR, **Terminate** el clúster y espera a `Terminated`.
3. Comprueba en EC2 que no quedan instancias ni volúmenes EBS de la práctica.
4. Pulsa **End Lab**.

## Evidencias para la entrega

1. Captura del clúster en estado **Waiting**, con las aplicaciones y los tipos de instancia.
2. Salida de `hdfs dfs -ls -h` y de `hdfs fsck ... -files -blocks -locations`.
3. Salida de `spark-submit pruebaSpark.py` con esquema, recuento y filas.
4. Confirmación de que el clúster quedó **Terminated** y el laboratorio cerrado.

No incluyas claves, credenciales ni capturas de la consola de AWS Details.
