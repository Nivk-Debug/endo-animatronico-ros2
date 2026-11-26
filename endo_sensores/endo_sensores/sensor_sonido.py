import numpy as np
import sounddevice as sd
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32


class SensorSonido(Node):
    def __init__(self):
        super().__init__('sensor_sonido')
        self.declare_parameter('umbral', 0.3)     # nivel a partir del cual es "ruido"
        self.declare_parameter('ganancia', 10.0)  # sube esto si tu micro es bajito
        self.pub_nivel = self.create_publisher(Float32, '/sonido/nivel', 10)
        self.pub_ruido = self.create_publisher(Bool, '/sonido/ruido', 10)
        self.anterior = False

        self.stream = sd.InputStream(channels=1, samplerate=16000,
                                     blocksize=1600, callback=self.audio_cb)
        self.stream.start()
        self.get_logger().info('Escuchando el microfono...')

    def audio_cb(self, indata, frames, time, status):
        ganancia = self.get_parameter('ganancia').value
        umbral = self.get_parameter('umbral').value

        nivel = min(float(np.sqrt(np.mean(indata ** 2))) * ganancia, 1.0)
        ruido = nivel > umbral

        self.pub_nivel.publish(Float32(data=nivel))
        self.pub_ruido.publish(Bool(data=ruido))

        if ruido and not self.anterior:
            self.get_logger().warn(f'¡Ruido detectado! nivel = {nivel:.2f}')
        self.anterior = ruido


def main():
    rclpy.init()
    rclpy.spin(SensorSonido())


if __name__ == '__main__':
    main()
