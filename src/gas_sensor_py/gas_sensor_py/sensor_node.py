import rclpy
from rclpy.node import Node
from gas_interfaces.msg import GasReading
import random


class GasSensor(Node):

    def __init__(self):
        super().__init__('gas_sensor_node') ## 노드 생성

        self.publisher = self.create_publisher(
            GasReading,
            '/gas/reading',
            10
        )

        self.timer = self.create_timer(
            1.0, self.publish_data
        )

    def publish_data(self):
        msg = GasReading()
        msg.gas_type = 'NH3'
        msg.concentration = random.uniform(0.0, 100.0)
        msg.temperature = random.uniform(20.0, 26.0)
        msg.humidity = random.uniform(40.0, 60.0)

        self.publisher.publish(msg)

        self.get_logger().info(
            f'{msg.gas_type} {msg.concentration:.2f} ppm'
        )


def main(args=None):
    rclpy.init(args=args)
    node = GasSensor()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
