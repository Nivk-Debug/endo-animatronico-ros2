# Genera worlds/pizzeria.sdf a partir de las listas de paredes y muebles.
# Uso: python3 tools/generar_pizzeria.py
walls = [  # (cx, cy, sx, sy)
    (1.75, 4, 13.65, 0.15),    # norte (salon + cocina)
    (-1.75, -4, 13.65, 0.15),  # sur (reparaciones + salon)
    # Pared este del salon (puerta a la cocina en y 1.8..3.4)
    (5, -1.1, 0.15, 5.95),
    (5, 3.7, 0.15, 0.75),
    # Pared oeste del salon (puerta a reparaciones en y -3.2..-1.6)
    (-5, -3.6, 0.15, 0.95),
    (-5, 1.2, 0.15, 5.75),
    (-1.5, 3.2, 0.15, 1.6),    # lateral del escenario
    # Oficina
    (3.5, -1, 3.15, 0.15),
    (2, -1.5, 0.15, 1.15),
    (2, -3.8, 0.15, 0.55),
    # Cocina (x 5..8.5, y 1..4)
    (8.5, 2.5, 0.15, 3.15),
    (6.75, 1, 3.65, 0.15),
    # Cuarto de reparaciones (x -8.5..-5, y -4..-0.5)
    (-8.5, -2.25, 0.15, 3.65),
    (-6.75, -0.5, 3.65, 0.15),
]
furniture = [  # (nombre, cx, cy, sx, sy, h, color)
    ("mesa1", -3.0, 0.0, 1.2, 0.7, 0.75, "0.6 0.25 0.1 1"),
    ("mesa2", 0.0, 0.0, 1.2, 0.7, 0.75, "0.6 0.25 0.1 1"),
    ("mesa3", -3.0, -2.5, 1.2, 0.7, 0.75, "0.6 0.25 0.1 1"),
    ("mesa4", 0.0, -2.5, 1.2, 0.7, 0.75, "0.6 0.25 0.1 1"),
    ("mostrador_premios", 2.5, 3.3, 1.2, 0.6, 0.9, "0.7 0.7 0.7 1"),
    ("escritorio", 4.2, -2.0, 0.6, 1.2, 0.75, "0.45 0.2 0.1 1"),
    ("cocina_isla", 6.9, 2.5, 1.0, 0.6, 0.9, "0.2 0.2 0.2 1"),
    ("cocina_mostrador", 8.15, 2.5, 0.5, 1.6, 0.9, "0.75 0.75 0.75 1"),
    ("taller_mesa", -7.6, -2.25, 0.8, 1.8, 0.9, "0.45 0.45 0.5 1"),
    ("taller_estante", -6.5, -0.85, 1.6, 0.4, 1.5, "0.55 0.4 0.2 1"),
]
WALL = "0.5 0.48 0.45 1"

def box(name, cx, cy, cz, sx, sy, sz, color):
    g = f"<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>"
    p = f"<pose>{cx} {cy} {cz} 0 0 0</pose>"
    return (f"        <collision name=\"{name}_c\">{p}{g}</collision>\n"
            f"        <visual name=\"{name}_v\">{p}{g}<material><ambient>{color}</ambient><diffuse>{color}</diffuse></material></visual>\n")

walls_xml = "".join(box(f"pared{i+1}", cx, cy, 1.25, sx, sy, 2.5, WALL) for i, (cx, cy, sx, sy) in enumerate(walls))
furn_xml = "".join(box(n, cx, cy, h/2, sx, sy, h, c) for n, cx, cy, sx, sy, h, c in furniture)

sdf = f"""<?xml version="1.0" ?>
<!--
  Pizzeria sencilla (17 x 8 m):
  - Escenario arriba a la izquierda (el robot empieza aqui)
  - Comedor con 4 mesas y mostrador de premios
  - Oficina abajo a la derecha (puerta de 1.6 m)
  - Cocina a la derecha (puerta de 1.6 m)
  - Cuarto de reparaciones a la izquierda (puerta de 1.6 m)
-->
<sdf version="1.9">
  <world name="pizzeria">

    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="gz-sim-logical-camera-system" name="gz::sim::systems::LogicalCamera"/>

    <light type="directional" name="sol">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 15 0 0 0</pose>
      <diffuse>0.6 0.6 0.6 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.3 0.2 -0.9</direction>
    </light>

    <!-- ===== Suelo + alfombra del comedor + madera del escenario (solo visual) ===== -->
    <model name="suelo">
      <static>true</static>
      <link name="link">
        <collision name="col">
          <geometry><plane><normal>0 0 1</normal><size>30 30</size></plane></geometry>
        </collision>
        <visual name="vis">
          <geometry><plane><normal>0 0 1</normal><size>30 30</size></plane></geometry>
          <material><ambient>0.35 0.35 0.35 1</ambient><diffuse>0.35 0.35 0.35 1</diffuse></material>
        </visual>
        <visual name="alfombra">
          <pose>-1.5 -1 0.006 0 0 0</pose>
          <geometry><box><size>6.5 5.5 0.01</size></box></geometry>
          <material><ambient>0.5 0.25 0.55 1</ambient><diffuse>0.5 0.25 0.55 1</diffuse></material>
        </visual>
        <visual name="baldosa_cocina">
          <pose>6.75 2.5 0.006 0 0 0</pose>
          <geometry><box><size>3.4 2.9 0.01</size></box></geometry>
          <material><ambient>0.75 0.72 0.55 1</ambient><diffuse>0.75 0.72 0.55 1</diffuse></material>
        </visual>
        <visual name="piso_taller">
          <pose>-6.75 -2.25 0.006 0 0 0</pose>
          <geometry><box><size>3.4 3.4 0.01</size></box></geometry>
          <material><ambient>0.25 0.3 0.28 1</ambient><diffuse>0.25 0.3 0.28 1</diffuse></material>
        </visual>
        <visual name="madera_escenario">
          <pose>-3.25 3.2 0.006 0 0 0</pose>
          <geometry><box><size>3.4 1.5 0.01</size></box></geometry>
          <material><ambient>0.4 0.25 0.12 1</ambient><diffuse>0.4 0.25 0.12 1</diffuse></material>
        </visual>
      </link>
    </model>

    <!-- ===== Paredes (altura 2.5 m) ===== -->
    <model name="pizzeria">
      <static>true</static>
      <link name="paredes">
{walls_xml}      </link>
    </model>

    <!-- ===== Muebles ===== -->
    <model name="muebles">
      <static>true</static>
      <link name="link">
{furn_xml}      </link>
    </model>

  </world>
</sdf>
"""
open(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "worlds", "pizzeria.sdf"), "w").write(sdf)
