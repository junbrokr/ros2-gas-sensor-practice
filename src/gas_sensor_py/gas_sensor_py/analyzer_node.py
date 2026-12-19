
import rclpy
from rclpy.node import Node
from gas_interfaces.msg import GasReading


class GasAnalyzer(Node):

    def __init__(self):
        super().__init__('gas_analyzer_node')
        self.declare_parameter('threshold', 70.0) 
        # 추가한 threshold 파라미터 : 기본 70.0

        self.subscription = self.create_subscription(
            GasReading,
            '/gas/reading',
            self.analyze_data,
            10
        )

    def analyze_data(self, msg):
        value = msg.concentration
        threshold = self.get_parameter('threshold').value
        if value >= threshold:
            self.get_logger().warn(
                f'{msg.gas_type} High reading: {value:.2f}'
            )
        else:
            self.get_logger().info(
                f'{msg.gas_type} Reading: {value:.2f}'
            )


def main(args=None):
    rclpy.init(args=args)
    node = GasAnalyzer()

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
