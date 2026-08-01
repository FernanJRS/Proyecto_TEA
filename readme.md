# Proyecto Tópicos Especiales y Avanzados (IS906) — Control MikroTik Router

**Nombre del estudiante:** Fernando Josué Rivera Sosa
**No. de Cuenta:** 20212120056

---

## 📋 Descripción del proyecto

Este proyecto consiste en el desarrollo de una aplicación de escritorio en **Python**, utilizando como framework para el frontend la librería **CustomTkinter**, cuyo objetivo es servir como **panel de control gráfico para administrar un router MikroTik** de forma remota, sin necesidad de usar directamente Winbox o la consola del router.

La aplicación se comunica con el router a través de **SSH** (usando autenticación por llave pública, sin contraseña), ejecutando comandos nativos de **RouterOS** desde scripts de shell generados dinámicamente por el propio programa en Python.

Entre las funcionalidades principales que ofrece el panel se encuentran:

- **Identidad del router:** consultar y modificar el nombre del equipo.
- **Direcciones IP:** agregar, consultar y eliminar direcciones IPv4 en las interfaces del router.
- **Monitoreo en tiempo real:** verificación de estado (Up/Down) y tráfico de entrada/salida de una interfaz, junto con monitoreo ICMP (ping) hacia una IP seleccionada.
- **Servidor DHCP:** creación, consulta (pools, servidores DHCP y redes DHCP) y eliminación de servidores DHCP.
- **Servidor DNS:** configuración, consulta y eliminación de los servidores DNS del router.
- **Rutas estáticas:** creación, consulta y eliminación de rutas estáticas.
- **Respaldos (Backups):** creación, visualización y eliminación de respaldos del router, transferidos automáticamente al equipo local mediante `scp`.

### Entorno de pruebas

Para el desarrollo y pruebas del proyecto se utilizó el siguiente entorno virtualizado:

- Una **máquina virtual** (VirtualBox/VMware) con la **ISO de MikroTik v7.21.4**, configurada como el router a administrar.
- Una **máquina Linux** (host o segunda VM) desde la cual se ejecuta la aplicación en Python, conectándose al router mediante SSH a través de una red interna/adaptador puente entre ambas máquinas.

---

## ⚙️ Requisitos

### Sistemas operativos
| Componente | Requisito |
|---|---|
| Equipo de control | Linux (probado en Ubuntu Server) (https://ubuntu.com/download/server) |
| Router | MikroTik RouterOS (https://mikrotik.com/download?architecture=arm64)|

### Software y librerías
- **Python 3.10+**
- **customtkinter** — Interfaz gráfica
- **Pillow (PIL)** — manejo de imágenes (íconos de estado en el monitoreo)
- **OpenSSH client** (`ssh`, `ssh-keygen`, `scp`) — comunicación con el router
- Módulos estándar de Python: `tkinter`, `os`, `subprocess`, `time` (ya incluidos con Python)

### En el router MikroTik
- Servicio SSH habilitado (`IP > Services > ssh`)
- Usuario administrativo (por defecto `admin`) con permisos suficientes
- Espacio disponible para backups si se usará esa funcionalidad

## 💻 Configuración de las Máquinas Virtuales
### En caso de utilizar un router virtual configurado con Virtual Box.
En Linux Base y RouterOS:
- Configurar los adaptadores de red de la interfaz del linux base y del router mikrotik como **Adaptador Solo Anfitrión (Host-only adapter)** 

### En caso de utilizar un router físico
En Linux Base
- Configurar el adaptador de red como **Adaptador Puente (Bridged Adapter)**

---

## 🚀 Instrucciones de instalación y ejecución

### 1. Clonar el repositorio y Renombrar carpeta

```bash
git clone https://github.com/FernanJRS/Proyecto_TEA.git
mv Proyecto_TEA TEA
cd TEA
```

### 2. Instalar dependencias del sistema y de Python

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv openssh-client

# Se usa --break-system-packages para instalar el paquete globalmente sin necesidad de usar un entorno virtual 
pip install customtkinter pillow --break-system-packages
```

> Si prefieres usar un entorno virtual:
> ```bash
> python3 -m venv venv
> source venv/bin/activate
> pip install customtkinter pillow
> ```

### 3. Generar la llave SSH para la conexión sin contraseña

En la máquina Linux donde correrá la aplicación:

```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/mikrotik_tea_key
# NOTA: Si tienes problemas para la conexión ssh entre el archivo de python y el router mikrotik puedes generar la llave de acceso (ssh) con el usuario normal (ssh-keygen -t rsa -b 4096 -f /home/*user*/.ssh/mikrotik_tea_key)
```

- Puedes dejar la frase de contraseña (*passphrase*) en blanco para que la conexión sea totalmente automática.
- Esto genera dos archivos: `mikrotik_tea_key` (privada) y `mikrotik_tea_key.pub` (pública).

### 4. Enviar la llave pública al router mediante `scp`

```bash
scp ~/.ssh/mikrotik_tea_key.pub admin@<IP_DEL_ROUTER>:/
```

Sustituye `<IP_DEL_ROUTER>` por la IP real de tu router (por ejemplo `192.168.56.120`) y en caso de usar tu usuario normal en lugar de poner como ruta **~/** usa **/home/*user*/.ssh** . Se te pedirá la contraseña del usuario `admin` **una única vez**, para esta transferencia.

### 5. Importar la llave dentro de RouterOS

Conéctate al router (por contraseña, la última vez) o desde Winbox/consola, y ejecuta:

```
/user ssh-keys import public-key-file=mikrotik_tea_key.pub user=admin
```

### 6. Probar la conexión sin contraseña

```bash
ssh -i ~/.ssh/mikrotik_tea_key admin@<IP_DEL_ROUTER>
```

Si conecta directamente sin pedir contraseña, la configuración fue exitosa.

### 7. Configurar las variables del proyecto

Antes de ejecutar la aplicación, edita al inicio de `mikrotik_system_customtkinter.py` los valores según tu entorno:

```python
linux_user = "tu_usuario_linux"
linux_password = "tu_contraseña_linux"
IP = "IP_DE_TU_ROUTER"
conexion = "ssh -T -o LogLevel=Error -i /home/"+linux_user+"/.ssh/mikrotik_tea_key admin@"+IP+" "
# NOTA: Se utiliza el párametro -T para formatear el resultado que devuelva la consola y -o LogLevel=Error para indicar al Router Miktrotik que solo muestre mensajes en pantalla si ocurre un error grave
```

Asegúrate también de dar permisos de lectura, escritura y ejecución a los scripts `.sh` incluidos:

```bash
chmod -R 777 *.sh
```

### 8. Ejecutar la aplicación desde la interfaz gráfica de linux
La interfaz gráfica utilizada para el proyecto fue xfce4
```bash
sudo apt-get update
sudo apt-get install xfce4
```
Para correr la aplicación:
```bash
python3 mikrotik_system_customtkinter.py
```

---

## 📁 Estructura del proyecto

```
TEA/
├── mikrotik_system_customtkinter.py   # Aplicación principal (GUI)
├── readme.md                          # Este archivo
│
├── backend/                           # Scripts de shell scripting (comandos SSH hacia el router)
│   ├── dhcp.sh                        # Configuración de servidor DHCP
│   ├── consulta_pool.sh               # Consulta de IP Pools
│   ├── consulta_dhcp.sh               # Consulta de servidores DHCP
│   ├── consulta_network.sh            # Consulta de redes DHCP
│   ├── configurar_dns.sh / eliminar_dns.sh
│   ├── route_add.sh / route_remove.sh # Rutas estáticas
│   ├── create_IP.sh / IPDelete.sh     # Gestión de direcciones IP
│   ├── routername.sh                  # Identidad del router
│   ├── start.sh / killProcess.sh      # Control del monitoreo en segundo plano
│   ├── monitorearip.sh / verificarconexion.sh
│   └── respaldoMK.sh                  # Creación de backups del router
│
├── assets/                            # Íconos usados en la ventana de monitoreo
│   └── on.gif / off.gif / gris.gif    # (on.png / off.png se ignoran, ver nota abajo)
│
├── data/                               # Salidas generadas en tiempo de ejecución (consultas al router)
│   └── *.txt                          # Se regeneran automáticamente al usar la app (ignorados por git)
│
└── Backups/                           # Respaldos (.backup) descargados del router vía scp
    └── *.backup                       # Se generan al usar la función de Backups (ignorados por git)
```

> Al clonar el repositorio por primera vez, `data/` puede aparecer vacía (o no existir) hasta la primera ejecución de la aplicación — si `data/` no existe físicamente, créala manualmente antes de correr el programa:
> ```bash
> mkdir -p data Backups
> ```

---

## 📝 Notas

- La aplicación genera algunos scripts `.sh` de forma dinámica en tiempo de ejecución (según los datos ingresados en los formularios), sobrescribiendo archivos como `dhcp.sh`, `route_add.sh`, `route_remove.sh`, `configurar_dns.sh` y `eliminar_dns.sh`.
- Los archivos `.txt` generados durante la ejecución (resultados de consultas) se ignoran en el control de versiones (ver `.gitignore`).
- Este proyecto fue desarrollado con fines académicos para la materia Tópicos Especiales y Avanzados como parte del proyecto final de la asignatura.
