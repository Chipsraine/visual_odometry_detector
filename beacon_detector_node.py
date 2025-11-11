#!/usr/bin/env python3
"""
ROS 2 нода для детекции ArUco маркеров с камеры дрона в Gazebo
Подписывается на /camera/image и публикует результаты детекции
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PoseStamped, Point
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np
import json

# Импортируем наш детектор
from beacon_detector import BeaconDetector


class BeaconDetectorNode(Node):
    """ROS 2 нода для детекции ArUco маркеров"""

    def __init__(self):
        super().__init__('beacon_detector_node')
        
        # Параметры ноды
        self.declare_parameter('marker_size', 0.07)  # Размер маркера в метрах
        self.declare_parameter('publish_visualization', True)  # Публиковать изображение с детекцией
        self.declare_parameter('camera_topic', '/camera/image')  # Топик камеры
        self.declare_parameter('camera_info_topic', '/camera/camera_info')  # Топик с параметрами камеры
        
        # Получение параметров
        marker_size = self.get_parameter('marker_size').value
        publish_viz = self.get_parameter('publish_visualization').value
        camera_topic = self.get_parameter('camera_topic').value
        camera_info_topic = self.get_parameter('camera_info_topic').value
        
        self.get_logger().info('=' * 70)
        self.get_logger().info('🚁 BEACON DETECTOR NODE - Запуск')
        self.get_logger().info('=' * 70)
        self.get_logger().info(f'Размер маркера: {marker_size}м')
        self.get_logger().info(f'Топик камеры: {camera_topic}')
        self.get_logger().info(f'Визуализация: {"Включена" if publish_viz else "Выключена"}')
        
        # Инициализация детектора
        self.detector = BeaconDetector(marker_size=marker_size)
        
        # CV Bridge для конвертации ROS Image <-> OpenCV
        self.bridge = CvBridge()
        
        # Флаги
        self.camera_info_received = False
        self.publish_visualization = publish_viz
        
        # Подписчики
        self.image_sub = self.create_subscription(
            Image,
            camera_topic,
            self.image_callback,
            10
        )
        
        self.camera_info_sub = self.create_subscription(
            CameraInfo,
            camera_info_topic,
            self.camera_info_callback,
            10
        )
        
        # Паблишеры
        # 1. Позиция дрона относительно первого обнаруженного маркера
        self.drone_pose_pub = self.create_publisher(
            PoseStamped,
            '/beacon_detector/drone_pose',
            10
        )
        
        # 2. JSON с полной информацией о всех детекциях
        self.detections_pub = self.create_publisher(
            String,
            '/beacon_detector/detections',
            10
        )
        
        # 3. Изображение с визуализацией (опционально)
        if self.publish_visualization:
            self.viz_image_pub = self.create_publisher(
                Image,
                '/beacon_detector/image_with_detections',
                10
            )
        
        # Статистика
        self.frame_count = 0
        self.detection_count = 0
        
        self.get_logger().info('✓ Нода готова к работе!')
        self.get_logger().info('  Ожидание изображений с камеры...')
        self.get_logger().info('=' * 70)

    def camera_info_callback(self, msg):
        """Callback для получения параметров камеры из CameraInfo"""
        if not self.camera_info_received:
            # Извлекаем матрицу камеры и коэффициенты дисторсии
            camera_matrix = np.array(msg.k).reshape(3, 3)
            dist_coeffs = np.array(msg.d)
            
            # Обновляем параметры детектора
            self.detector.set_camera_params(camera_matrix, dist_coeffs)
            
            self.camera_info_received = True
            self.get_logger().info('✓ Параметры камеры получены из CameraInfo')
            self.get_logger().info(f'  Разрешение: {msg.width}x{msg.height}')
            self.get_logger().info(f'  Focal length: fx={camera_matrix[0,0]:.1f}, fy={camera_matrix[1,1]:.1f}')

    def image_callback(self, msg):
        """Callback для обработки изображений с камеры"""
        self.frame_count += 1
        
        try:
            # Конвертация ROS Image -> OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # Детекция маркеров
            results, image = self.detector.detect_from_image(cv_image)
            
            # Обработка результатов
            if results:
                self.detection_count += 1
                
                # Логирование каждой 30-й детекции (чтобы не спамить)
                if self.detection_count % 30 == 0:
                    self.get_logger().info(f'✓ Обнаружено маркеров: {len(results)}')
                    for res in results:
                        drone_pos = res['drone_pos']
                        self.get_logger().info(
                            f"  ID {res['tag_id']}: "
                            f"X={drone_pos['x']:+.2f}м Y={drone_pos['y']:+.2f}м Z={drone_pos['z']:+.2f}м "
                            f"Dist={res['distance']:.2f}м"
                        )
                
                # Публикация позиции дрона (относительно первого маркера)
                self.publish_drone_pose(results[0], msg.header)
                
                # Публикация полной информации о детекциях
                self.publish_detections_json(results, msg.header)
                
                # Визуализация (если включена)
                if self.publish_visualization:
                    viz_image = self.detector.draw_detections(image.copy(), results)
                    self.publish_visualization_image(viz_image, msg.header)
            
            else:
                # Маркеры не обнаружены (логируем редко)
                if self.frame_count % 100 == 0:
                    self.get_logger().info(f'⚠ Кадр {self.frame_count}: маркеры не обнаружены')
        
        except Exception as e:
            self.get_logger().error(f'Ошибка обработки изображения: {str(e)}')

    def publish_drone_pose(self, detection_result, header):
        """Публикация позиции дрона как PoseStamped"""
        pose_msg = PoseStamped()
        pose_msg.header = header
        pose_msg.header.frame_id = 'camera_link'  # Координаты относительно камеры
        
        drone_pos = detection_result['drone_pos']
        pose_msg.pose.position.x = drone_pos['x']
        pose_msg.pose.position.y = drone_pos['y']
        pose_msg.pose.position.z = drone_pos['z']
        
        # Ориентация (можно добавить из углов Эйлера если нужно)
        pose_msg.pose.orientation.w = 1.0
        
        self.drone_pose_pub.publish(pose_msg)

    def publish_detections_json(self, results, header):
        """Публикация полной информации о детекциях в JSON формате"""
        detections_data = {
            'timestamp': header.stamp.sec + header.stamp.nanosec * 1e-9,
            'frame_id': header.frame_id,
            'num_detections': len(results),
            'detections': []
        }
        
        for res in results:
            detection = {
                'tag_id': res['tag_id'],
                'drone_position': res['drone_pos'],
                'marker_position': res['marker_pos'],
                'orientation': res['orientation'],
                'distance': res['distance']
            }
            detections_data['detections'].append(detection)
        
        json_msg = String()
        json_msg.data = json.dumps(detections_data, indent=2)
        self.detections_pub.publish(json_msg)

    def publish_visualization_image(self, cv_image, header):
        """Публикация изображения с визуализацией детекций"""
        try:
            viz_msg = self.bridge.cv2_to_imgmsg(cv_image, encoding='bgr8')
            viz_msg.header = header
            self.viz_image_pub.publish(viz_msg)
        except Exception as e:
            self.get_logger().error(f'Ошибка публикации визуализации: {str(e)}')


def main(args=None):
    """Главная функция"""
    rclpy.init(args=args)
    
    try:
        node = BeaconDetectorNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'Ошибка: {e}')
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
