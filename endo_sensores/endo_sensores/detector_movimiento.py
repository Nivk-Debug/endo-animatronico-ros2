import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32
from ros_gz_interfaces.msg import LogicalCameraImage


class DetectorMovimiento(Node):
    def __init__(self):
        super().__init__('detector_movimiento')
        self.create_subscription(LogicalCameraImage, '/movimiento/raw', self.cb, 10)
        self.pub_det = self.create_publisher(Bool, '/movimiento/detectado', 10)
        self.pub_dist = self.create_publisher(Float32, '/movimiento/distancia', 10)
        self.anterior = False
        self.ignorar = ['suelo', 'pizzeria', 'muebles', 'pared_fondo', 'endo01']
        self.get_logger().info('Sensor de movimiento listo')

    def cb(self, msg):
        objetos = []
        for m in msg.model:
            if m.name in self.ignorar:
                continue
            p = m.pose.position
            objetos.append((m.name, math.sqrt(p.x**2 + p.y**2 + p.z**2)))

        detectado = len(objetos) > 0
        distancia = min(d for _, d in objetos) if detectado else -1.0

        self.pub_det.publish(Bool(data=detectado))
        self.pub_dist.publish(Float32(data=float(distancia)))

        if detectado != self.anterior:
            if detectado:
                nombres = ', '.join(n for n, _ in objetos)
                self.get_logger().warn(f'¡Movimiento detectado! {nombres} a {distancia:.2f} m')
            else:
                self.get_logger().info('Zona despejada')
            self.anterior = detectado


def main():
    rclpy.init()
    rclpy.spin(DetectorMovimiento())


if __name__ == '__main__':
    main()
