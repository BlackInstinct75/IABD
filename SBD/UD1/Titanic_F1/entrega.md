# Entrega SBD: Titanic y almacenamiento

- Nombre: Francisco Javier Porta Borge
- Fecha: 02/12/2026
- Origen del CSV original: Repositorio de PIA, ruta `03-machine-learning/03-practicas/titanic.csv`
- Servicio realmente utilizado (AWS S3 / RustFS / ninguno): AWS S3
- Bucket creado o reutilizado e identificación: Bucket creado
- Configuración de privacidad y bloqueo de acceso público: Bucket privado con "Block all public access" activado. El objeto no se ha publicado ni compartido.
- Objeto subido y pasos realizados:
  1. Inicio del laboratorio en Learner Lab (Start Lab) y acceso a la consola de S3.
  2. Creación del Bucket y subida del `titanic.csv` original al bucket, con permisos por defecto.
  3. Descarga del objeto desde S3.
  4. Cálculo del SHA-256 con `sha256sum` antes de subirlo y después de descargarlo.
- Descarga y ubicación local utilizada: ~/Downloads/titanic.csv
- SHA-256 calculado del archivo descargado: `8331e5a2532f5fdb66153a8fc053df08a7dc9d2584f246c7fb1752f0a7139ca5`
- SHA-256 esperado: `8331e5a2532f5fdb66153a8fc053df08a7dc9d2584f246c7fb1752f0a7139ca5`
- ¿Coinciden? Resultado: Sí, coinciden. El archivo descargado es idéntico al original
- Evidencia de lo realizado e incidencias, si las hubo: Salida del terminal con el SHA-256 del archivo antes de subirlo (original) y tras descargarlo de S3. Ambas huellas coinciden con la esperada.

  ```text
  # 1) Archivo ORIGINAL (antes de subirlo a S3)
  portam@portam-virtualbox:~/Downloads$ sha256sum titanic.csv
  8331e5a2532f5fdb66153a8fc053df08a7dc9d2584f246c7fb1752f0a7139ca5  titanic.csv

  # 2) Archivo DESCARGADO de S3
  portam@portam-virtualbox:~/Downloads$ sha256sum titanic.csv
  8331e5a2532f5fdb66153a8fc053df08a7dc9d2584f246c7fb1752f0a7139ca5  titanic.csv
  ```

- Declaración de uso de IA: herramientas usadas y para qué, o «No he utilizado IA»: No he utilizado IA

No incluyas datos, credenciales, claves ni tokens.
