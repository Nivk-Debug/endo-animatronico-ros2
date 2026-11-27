# Endoesqueleto animatrónico — ROS 2

Simulación de un endoesqueleto animatrónico en **ROS 2 Jazzy** y **Gazebo Harmonic**.
El robot es una base móvil diferencial con cabeza, brazos y piernas articulados,
una cámara, un lidar y sensores de movimiento y sonido. Se mueve dentro de una
pizzería simulada, puede construir un mapa con SLAM y navegar de forma autónoma con Nav2.

![TF tree](docs/tf_tree.png)

## Estructura del repositorio

| Paquete / carpeta  | Contenido |
|--------------------|-----------|
| `endo_description` | Modelo URDF/xacro del robot, `ros2_control` (controladores de articulaciones y `diff_drive_controller`), sensores de Gazebo, bridge ROS ↔ Gazebo, mundos (`pizzeria`, `pizzeria_grande`, `escenario`) y launch de RViz/Gazebo. |
| `endo_sensores`    | Nodos en Python: `detector_movimiento` (cámara lógica) y `sensor_sonido` (micrófono). |
| `endo_navigation`  | SLAM con `slam_toolbox`, navegación con Nav2 y el mapa guardado de la pizzería. |
| `docs/`            | Diagrama del árbol de TF (`tf_tree.png` / `tf_tree.pdf`). |

## Requisitos

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Harmonic

Dependencias de ROS (se instalan con `rosdep`, ver abajo):
`xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`,
`ros_gz_sim`, `ros_gz_bridge`, `gz_ros2_control`, `controller_manager`,
`joint_state_broadcaster`, `joint_trajectory_controller`, `diff_drive_controller`,
`slam_toolbox`, `nav2_bringup`, `nav2_map_server`, `ros_gz_interfaces`.

Para el sensor de sonido también se necesita:

```bash
sudo apt install python3-numpy libportaudio2
pip install sounddevice
```

## Instalación

```bash
mkdir -p ~/endo_ws
cd ~/endo_ws
git clone <url-del-repo> src
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## Uso

### Ver el modelo en RViz

```bash
ros2 launch endo_description display.launch.py
```

Abre RViz con `joint_state_publisher_gui` para mover las articulaciones a mano.

### Simulación en Gazebo

```bash
ros2 launch endo_description gazebo.launch.py
```

Arranca Gazebo con el mundo `pizzeria.sdf`, hace aparecer al robot `endo01` en la
oficina y lanza el bridge, RViz, los nodos de sensores y los controladores:

- `joint_state_broadcaster`
- `cabeza_controller`, `brazo_izq_controller`, `brazo_der_controller`, `piernas_controller`
  (`JointTrajectoryController`)
- `diff_drive_controller`

Para mover el robot con el teclado (el controlador espera `TwistStamped`):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/diff_drive_controller/cmd_vel
```

### Construir un mapa (SLAM)

Con la simulación corriendo:

```bash
ros2 launch endo_navigation slam.launch.py
```

Recorre la pizzería con el teleop y guarda el mapa:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/endo_ws/src/endo_navigation/maps/pizzeria
```

### Navegación autónoma (Nav2)

Con la simulación corriendo (y sin SLAM):

```bash
ros2 launch endo_navigation nav2.launch.py
```

Carga `maps/pizzeria.yaml`. En RViz, marca la posición inicial con **2D Pose Estimate**
y envía metas con **Nav2 Goal**.

## Topics principales

| Topic | Tipo | Descripción |
|-------|------|-------------|
| `/diff_drive_controller/cmd_vel` | `geometry_msgs/TwistStamped` | Velocidad de la base |
| `/odom` | `nav_msgs/Odometry` | Odometría (publicada por Gazebo) |
| `/scan` | `sensor_msgs/LaserScan` | Lidar |
| `/camara/image`, `/camara/camera_info` | `sensor_msgs/Image`, `CameraInfo` | Cámara de la cabeza |
| `/movimiento/raw` | `ros_gz_interfaces/LogicalCameraImage` | Datos crudos del sensor de movimiento |
| `/movimiento/detectado` | `std_msgs/Bool` | `true` si hay algo delante del sensor |
| `/movimiento/distancia` | `std_msgs/Float32` | Distancia al objeto más cercano (`-1` si no hay) |
| `/sonido/nivel` | `std_msgs/Float32` | Nivel de sonido del micrófono (0–1) |
| `/sonido/ruido` | `std_msgs/Bool` | `true` si el nivel supera el umbral |

## Nodos de `endo_sensores`

- **`detector_movimiento`**: lee la cámara lógica de Gazebo, ignora los modelos del
  escenario (`suelo`, `pizzeria`, `muebles`, `pared_fondo`, `endo01`) y avisa cuando
  aparece otro objeto.
- **`sensor_sonido`**: escucha el micrófono del equipo. Parámetros:
  - `umbral` (por defecto `0.3`): nivel a partir del cual se considera ruido.
  - `ganancia` (por defecto `10.0`): súbela si el micrófono es bajo.

## Herramientas

- `endo_description/tools/generar_pizzeria.py`: genera `worlds/pizzeria.sdf` a partir de
  las listas de paredes y muebles.
- `endo_navigation/config/configurar_nav2.py`: genera `nav2_params.yaml` a partir de la
  configuración por defecto de Nav2, adaptada al robot.

## Autores

_Pendiente_

## Licencia

_Pendiente_
