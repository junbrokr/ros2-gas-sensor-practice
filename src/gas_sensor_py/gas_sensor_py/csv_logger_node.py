import csv
import os
from datetime import datetime

import rclpy
from rclpy.node import Node
from gas_interfaces.msg import GasReading


class CsvLogger(Node):

    def __init__(self):
        super().__init__('csv_logger_node')
        self.declare_parameter('path', '~/ros2_ws/logs/gas_log.csv')
        path = os.path.expanduser(self.get_parameter('path').value)
        os.makedirs(os.path.dirname(path), exist_ok=True)

        is_new = not os.path.exists(path) or os.path.getsize(path) == 0
        self.file = open(path, 'a', newline='', encoding='utf-8')
        self.writer = csv.writer(self.file)
        if is_new:
            self.writer.writerow(
                ['time', 'gas_type', 'concentration', 'temperature', 'humidity'])

        self.create_subscription(GasReading, '/gas/reading', self.on_reading, 10)
        self.get_logger().info(f'Logging to {path}')

    def on_reading(self, msg):
        self.writer.writerow([
            datetime.now().isoformat(timespec='milliseconds'),
            msg.gas_type,
            f'{msg.concentration:.2f}',
            f'{msg.temperature:.2f}',
            f'{msg.humidity:.2f}',
        ])
        self.file.flush()  # 노드가 갑자기 꺼져도 데이터가 남게


def main(args=None):
    rclpy.init(args=args)
    node = CsvLogger()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.file.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
