import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('endo_description')
    xacro_file = os.path.join(pkg, 'urdf', 'endo.urdf.xacro')
    world_file = os.path.join(pkg, 'worlds', 'pizzeria.sdf')
    bridge_file = os.path.join(pkg, 'config', 'bridge.yaml')
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    rsp = Node(
        package='robot_state_publisher', executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen',
    )

    # El robot aparece en la oficina
    spawn = Node(
        package='ros_gz_sim', executable='create',
        arguments=['-topic', 'robot_description', '-name', 'endo01',
                   '-x', '-3.2', '-y', '3.2', '-z', '0.02', '-Y', '-1.5708'],
        output='screen',
    )

    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        parameters=[{'config_file': bridge_file, 'use_sim_time': True}],
        output='screen',
    )

    rviz = Node(
        package='rviz2', executable='rviz2',
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    movimiento = Node(
        package='endo_sensores', executable='detector_movimiento',
        parameters=[{'use_sim_time': True}],
        output='screen', emulate_tty=True,
    )

    sonido = Node(
        package='endo_sensores', executable='sensor_sonido',
        output='screen', emulate_tty=True,
    )

    # Controladores: se cargan cuando el robot ya aparecio en Gazebo
    controladores = Node(
        package='controller_manager', executable='spawner',
        arguments=['joint_state_broadcaster',
                   'cabeza_controller',
                   'brazo_izq_controller',
                   'brazo_der_controller',
                   'piernas_controller',
                   'diff_drive_controller'],
        output='screen',
    )
    iniciar_controladores = RegisterEventHandler(
        OnProcessExit(target_action=spawn, on_exit=[controladores])
    )

    return LaunchDescription([gz_sim, rsp, spawn, bridge, rviz,
                              movimiento, sonido, iniciar_controladores])
