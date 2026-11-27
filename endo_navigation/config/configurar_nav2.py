"""Genera nav2_params.yaml a partir de la configuracion por defecto de Nav2,
ajustada al robot endo01."""
import os
import yaml

ORIGEN = '/opt/ros/jazzy/share/nav2_bringup/params/nav2_params.yaml'
DESTINO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nav2_params.yaml')

p = yaml.safe_load(open(ORIGEN))


def cambiar_base_link(obj):
    """Nuestro robot usa base_footprint como marco principal."""
    if isinstance(obj, dict):
        return {k: cambiar_base_link(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [cambiar_base_link(v) for v in obj]
    if obj == 'base_link':
        return 'base_footprint'
    return obj


p = cambiar_base_link(p)

# --- AMCL: posicion inicial = escenario (no hace falta usar 2D Pose Estimate) ---
amcl = p['amcl']['ros__parameters']
amcl['set_initial_pose'] = True
amcl['initial_pose'] = {'x': -3.2, 'y': 3.2, 'z': 0.0, 'yaw': -1.5708}

# --- En ROS 2 Jazzy, diff_drive_controller recibe TwistStamped ---
for nodo in ['controller_server', 'behavior_server', 'velocity_smoother',
             'collision_monitor', 'docking_server']:
    if nodo in p:
        p[nodo]['ros__parameters']['enable_stamped_cmd_vel'] = True

# --- La salida final de Nav2 va al controlador de las ruedas ---
p['collision_monitor']['ros__parameters']['cmd_vel_out_topic'] = '/diff_drive_controller/cmd_vel'

# --- Controlador: Regulated Pure Pursuit (mas liviano que MPPI para un laptop) ---
p['controller_server']['ros__parameters']['FollowPath'] = {
    'plugin': 'nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController',
    'desired_linear_vel': 0.35,
    'lookahead_dist': 0.6,
    'min_lookahead_dist': 0.3,
    'max_lookahead_dist': 0.9,
    'lookahead_time': 1.5,
    'rotate_to_heading_angular_vel': 0.6,
    'transform_tolerance': 0.1,
    'use_velocity_scaled_lookahead_dist': False,
    'min_approach_linear_velocity': 0.05,
    'approach_velocity_scaling_dist': 0.6,
    'use_collision_detection': True,
    'max_allowed_time_to_collision_up_to_carrot': 1.0,
    'use_regulated_linear_velocity_scaling': True,
    'use_cost_regulated_linear_velocity_scaling': False,
    'regulated_linear_scaling_min_radius': 0.9,
    'regulated_linear_scaling_min_speed': 0.25,
    'use_rotate_to_heading': True,
    'allow_reversing': False,
    'rotate_to_heading_min_angle': 0.785,
    'max_angular_accel': 1.0,
    'max_robot_pose_search_dist': 10.0,
}

# --- Tamano del robot (base + brazos a los lados) ---
for c in ['local_costmap', 'global_costmap']:
    cfg = p[c][c]['ros__parameters']
    cfg.pop('footprint', None)
    cfg['robot_radius'] = 0.35
    if 'inflation_layer' in cfg:
        cfg['inflation_layer']['inflation_radius'] = 0.6

# --- Velocidades suaves: el robot es alto ---
vs = p['velocity_smoother']['ros__parameters']
vs['max_velocity'] = [0.4, 0.0, 0.8]
vs['min_velocity'] = [-0.4, 0.0, -0.8]
vs['max_accel'] = [0.8, 0.0, 0.8]
vs['max_decel'] = [-0.8, 0.0, -0.8]

yaml.safe_dump(p, open(DESTINO, 'w'), sort_keys=False)
print('Configuracion creada en', DESTINO)
