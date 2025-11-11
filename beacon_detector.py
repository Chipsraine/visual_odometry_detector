#!/usr/bin/env python3
"""
Детектор ArUco маркеров для визуальной одометрии (ROS 2 версия)
Работает с OpenCV Mat напрямую (без загрузки из файла)
"""

import cv2
import numpy as np


def get_aruco_dict_and_params():
    """Получить ArUco словарь и параметры (OpenCV 4.7+)"""
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
    aruco_params = cv2.aruco.DetectorParameters()
    return aruco_dict, aruco_params


class BeaconDetector:
    """Детектор маяков с ArUco маркерами"""

    def __init__(self, marker_size=0.07, camera_matrix=None, dist_coeffs=None):
        """
        Инициализация детектора
        
        Args:
            marker_size: Размер маркера в метрах (по умолчанию 0.17м)
            camera_matrix: Матрица камеры 3x3 (опционально)
            dist_coeffs: Коэффициенты дисторсии (опционально)
        """
        self.marker_size = marker_size
        self.detector_type = 'opencv-aruco'

        # ArUco словарь и параметры
        self.aruco_dict, self.aruco_params = get_aruco_dict_and_params()

        # Создаем детектор (OpenCV 4.7+)
        self.aruco_detector = cv2.aruco.ArucoDetector(self.aruco_dict, self.aruco_params)

        # Параметры камеры
        if camera_matrix is not None and dist_coeffs is not None:
            self.camera_matrix = camera_matrix
            self.dist_coeffs = dist_coeffs
        else:
            # Параметры по умолчанию (1280x720, FOV 80°)
            self.camera_matrix, self.dist_coeffs = self._create_default_camera_params()

        print("✓ Детектор ArUco инициализирован")
        print(f"  OpenCV версия: {cv2.__version__}")
        print(f"  Размер маркера: {self.marker_size}м")
        print(f"  Словарь: DICT_6X6_250")

    def _create_default_camera_params(self):
        """Параметры камеры по умолчанию: 1280x720, FOV 80°"""
        width = 1280
        height = 720
        fov_deg = 80

        fov_rad = np.radians(fov_deg)
        fx = width / (2 * np.tan(fov_rad / 2))
        fy = fx
        cx = width / 2
        cy = height / 2

        camera_matrix = np.array([
            [fx, 0, cx],
            [0, fy, cy],
            [0, 0, 1]
        ], dtype=np.float64)

        dist_coeffs = np.zeros(5, dtype=np.float64)

        return camera_matrix, dist_coeffs

    def set_camera_params(self, camera_matrix, dist_coeffs):
        """
        Установить параметры камеры
        
        Args:
            camera_matrix: Матрица камеры 3x3
            dist_coeffs: Коэффициенты дисторсии
        """
        self.camera_matrix = camera_matrix
        self.dist_coeffs = dist_coeffs
        print("✓ Параметры камеры обновлены")

    def detect_from_image(self, cv_image):
        """
        Детекция ArUco маркеров из OpenCV изображения
        
        Args:
            cv_image: OpenCV изображение (BGR или Grayscale)
            
        Returns:
            results: Список обнаруженных маркеров
            image: Исходное изображение (BGR)
        """
        # Проверка входного изображения
        if cv_image is None:
            raise ValueError("Изображение пустое")

        # Конвертация в BGR если нужно
        if len(cv_image.shape) == 2:
            image = cv2.cvtColor(cv_image, cv2.COLOR_GRAY2BGR)
            gray = cv_image
        else:
            image = cv_image
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

        # Детекция маркеров
        corners, ids, rejected = self.aruco_detector.detectMarkers(gray)

        results = []

        if ids is not None and len(ids) > 0:
            # Создаем objPoints для каждого маркера
            obj_points = self._get_marker_object_points(self.marker_size)

            for i, tag_id in enumerate(ids.flatten()):
                # Оценка позы для каждого маркера отдельно
                success, rvec, tvec = cv2.solvePnP(
                    obj_points,
                    corners[i][0],
                    self.camera_matrix,
                    self.dist_coeffs,
                    flags=cv2.SOLVEPNP_IPPE_SQUARE
                )

                if success:
                    rvec = rvec.flatten()
                    tvec = tvec.flatten()

                    # Матрица вращения
                    rotation_matrix, _ = cv2.Rodrigues(rvec)

                    # Координаты маркера в системе камеры
                    x_marker = tvec[0]
                    y_marker = tvec[1]
                    z_marker = tvec[2]

                    # Координаты дрона относительно маркера (инверсия)
                    drone_x = -x_marker
                    drone_y = -y_marker
                    drone_z = z_marker

                    # Углы Эйлера
                    roll, pitch, yaw = self._rotation_to_euler(rotation_matrix)

                    result = {
                        'tag_id': int(tag_id),
                        'marker_pos': {'x': x_marker, 'y': y_marker, 'z': z_marker},
                        'drone_pos': {'x': drone_x, 'y': drone_y, 'z': drone_z},
                        'orientation': {
                            'roll': np.degrees(roll),
                            'pitch': np.degrees(pitch),
                            'yaw': np.degrees(yaw)
                        },
                        'corners': corners[i][0],
                        'distance': float(np.linalg.norm(tvec))  # Расстояние до маркера
                    }
                    results.append(result)

        return results, image

    def detect(self, image_path):
        """
        Детекция ArUco маркеров из файла (для обратной совместимости)
        
        Args:
            image_path: Путь к файлу изображения
            
        Returns:
            results: Список обнаруженных маркеров
            image: Загруженное изображение
        """
        # Загрузка
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Не удалось загрузить: {image_path}")

        return self.detect_from_image(image)

    def _get_marker_object_points(self, marker_size):
        """3D координаты углов маркера в системе координат маркера"""
        half_size = marker_size / 2
        obj_points = np.array([
            [-half_size, half_size, 0],
            [half_size, half_size, 0],
            [half_size, -half_size, 0],
            [-half_size, -half_size, 0]
        ], dtype=np.float32)
        return obj_points

    def _rotation_to_euler(self, R):
        """Конвертация матрицы вращения в углы Эйлера (ZYX convention)"""
        sy = np.sqrt(R[0, 0] ** 2 + R[1, 0] ** 2)

        singular = sy < 1e-6

        if not singular:
            roll = np.arctan2(R[2, 1], R[2, 2])
            pitch = np.arctan2(-R[2, 0], sy)
            yaw = np.arctan2(R[1, 0], R[0, 0])
        else:
            roll = np.arctan2(-R[1, 2], R[1, 1])
            pitch = np.arctan2(-R[2, 0], sy)
            yaw = 0

        return roll, pitch, yaw

    @staticmethod
    def draw_detections(image, results):
        """
        Рисует рамки и информацию вокруг обнаруженных маркеров
        
        Args:
            image: OpenCV изображение (модифицируется in-place)
            results: Список результатов детекции
            
        Returns:
            image: Изображение с нарисованными детекциями
        """
        for result in results:
            corners = result['corners'].astype(int)
            tag_id = result['tag_id']

            # Рамка вокруг маркера
            cv2.polylines(image, [corners], True, (0, 255, 0), 3)

            # Центр маркера
            center = corners.mean(axis=0).astype(int)

            # ID маркера
            cv2.putText(
                image,
                f"ID: {tag_id}",
                tuple(center - [0, 30]),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2
            )

            # Координаты дрона
            drone_pos = result['drone_pos']
            text = f"Drone: X={drone_pos['x']:.2f} Y={drone_pos['y']:.2f} Z={drone_pos['z']:.2f}m"
            cv2.putText(
                image,
                text,
                tuple(center + [0, 25]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

            # Расстояние до маркера
            distance_text = f"Dist: {result['distance']:.2f}m"
            cv2.putText(
                image,
                distance_text,
                tuple(center + [0, 50]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

        return image


if __name__ == '__main__':
    print(f"\n🔍 BeaconDetector для ROS 2")
    print(f"OpenCV версия: {cv2.__version__}")
    detector = BeaconDetector()
    print(f"✓ Детектор готов к работе!\n")
