# 🚁 Visual Odometry Detector

ROS 2 система визуальной одометрии для автономного дрона с использованием ArUco маркеров в симуляторе Gazebo.

![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-blue)
![Python](https://img.shields.io/badge/Python-3.10-green)
![OpenCV](https://img.shields.io/badge/OpenCV-4.12-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📖 Описание проекта

Система детекции ArUco маркеров с камеры дрона для вычисления относительной позиции в реальном времени. Проект разработан для симуляции в Gazebo с использованием ArduPilot и QGroundControl.

### Основные возможности

- ✅ Детекция ArUco маркеров (словарь DICT_6X6_250)
- ✅ Вычисление 3D позиции дрона относительно маркеров
- ✅ Поддержка множественных маркеров одновременно (до 5)
- ✅ Публикация данных в ROS 2 топики
- ✅ Визуализация детекций на изображении
- ✅ Интеграция с Gazebo через ros_gz_bridge
- ✅ Калибровка камеры из CameraInfo

## 🛠️ Технологический стек

### Платформа и окружение
- **ОС**: Ubuntu 22.04 (Jammy)
- **ROS 2**: Humble Hawksbill
- **Python**: 3.10.12
- **Симулятор**: Gazebo (Harmonic/Garden)

### Основные библиотеки

#### Python пакеты
```
opencv-python==4.12.0       # Компьютерное зрение
opencv-contrib-python==4.12.0  # Дополнительные модули OpenCV (ArUco)
numpy==1.26.4               # Численные вычисления (важно: <2.0)
```

#### ROS 2 пакеты
```
rclpy                       # Python клиент для ROS 2
sensor_msgs                 # Сообщения датчиков (Image, CameraInfo)
geometry_msgs               # Геометрические сообщения (PoseStamped)
std_msgs                    # Стандартные сообщения (String)
cv_bridge                   # Конвертация ROS Image ↔ OpenCV
image_transport             # Транспорт изображений
```

### Компоненты системы
- **ArduPilot**: Автопилот дрона
- **QGroundControl**: Управление дроном
- **RViz**: Визуализация ROS 2
- **ros_gz_bridge**: Мост между Gazebo и ROS 2

## 📁 Структура проекта

```
visual_odometry_detector/
├── visual_odometry_detector/          # Основной пакет
│   ├── __init__.py                    # Инициализация пакета
│   ├── beacon_detector.py             # Детектор ArUco маркеров
│   │   └── class BeaconDetector       # Основной класс детектора
│   └── beacon_detector_node.py        # ROS 2 нода
│       └── class BeaconDetectorNode   # ROS 2 интерфейс
│
├── launch/                            # Launch файлы
│   └── detector.launch.py             # Запуск детектора
│
├── config/                            # Конфигурационные файлы
│   └── detector_params.yaml           # Параметры детектора
│
├── resource/                          # Ресурсы ROS 2
│   └── visual_odometry_detector       # Файл ресурса пакета
│
├── setup.py                           # Установка Python пакета
├── package.xml                        # Описание ROS 2 пакета
├── README.md                          # Этот файл
├── QUICKSTART.md                      # Быстрый старт
└── run_detector.sh                    # Скрипт запуска
```

## 🔧 Архитектура системы

### Компоненты детектора

#### 1. BeaconDetector (`beacon_detector.py`)
Основной класс обработки изображений:
- **Инициализация**: Настройка ArUco детектора и параметров камеры
- **Детекция**: Поиск маркеров на изображении
- **Оценка позы**: Вычисление 3D координат через solvePnP
- **Визуализация**: Отрисовка рамок и информации

```python
detector = BeaconDetector(marker_size=0.07)  # Размер маркера в метрах
results, image = detector.detect_from_image(cv_image)
```

#### 2. BeaconDetectorNode (`beacon_detector_node.py`)
ROS 2 интерфейс:
- **Subscribers**: Подписка на /camera/image и /camera/camera_info
- **Publishers**: Публикация результатов в топики
- **Callbacks**: Обработка входящих сообщений

### Поток данных

```
Gazebo Camera
      ↓
ros_gz_bridge
      ↓
/camera/image (sensor_msgs/Image) → BeaconDetectorNode
      ↓                                      ↓
cv_bridge                         /camera/camera_info
      ↓                                      ↓
OpenCV Mat                          Camera Parameters
      ↓                                      ↓
BeaconDetector.detect_from_image()  ←───────┘
      ↓
ArUco Detection + Pose Estimation
      ↓
Results (marker_pos, drone_pos, orientation)
      ↓
      ├─→ /beacon_detector/drone_pose (PoseStamped)
      ├─→ /beacon_detector/detections (String/JSON)
      └─→ /beacon_detector/image_with_detections (Image)
```

## 📊 ROS 2 Топики

### Входные топики (подписка)
| Топик | Тип | Частота | Описание |
|-------|-----|---------|----------|
| `/camera/image` | `sensor_msgs/Image` | ~8 Hz | Изображения с камеры дрона |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | ~8 Hz | Параметры калибровки камеры |

### Выходные топики (публикация)
| Топик | Тип | Описание |
|-------|-----|----------|
| `/beacon_detector/drone_pose` | `geometry_msgs/PoseStamped` | Позиция дрона (X, Y, Z) относительно первого маркера |
| `/beacon_detector/detections` | `std_msgs/String` | Полная информация о всех детекциях (JSON) |
| `/beacon_detector/image_with_detections` | `sensor_msgs/Image` | Изображение с визуализацией (рамки, ID, координаты) |

### Формат JSON детекций

```json
{
  "timestamp": 1762837111.495,
  "frame_id": "camera_link",
  "num_detections": 5,
  "detections": [
    {
      "tag_id": 0,
      "drone_position": {"x": 1.59, "y": 0.20, "z": 3.10},
      "marker_position": {"x": -1.59, "y": -0.20, "z": 3.10},
      "orientation": {"roll": 2.5, "pitch": 1.2, "yaw": 45.3},
      "distance": 3.28
    }
  ]
}
```

## 🎯 Система координат

### Система координат камеры (правосторонняя)
- **X**: Вправо от камеры (→)
- **Y**: Вниз от камеры (↓)
- **Z**: Вперёд от камеры (вглубь сцены)

### Позиция дрона
Вычисляется как **инверсия** позиции маркера:
```python
drone_x = -marker_x
drone_y = -marker_y
drone_z = marker_z  # Высота над маркером
```

## 🔬 Алгоритм детекции

### 1. Предобработка
```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
```

### 2. Детекция маркеров
```python
corners, ids, rejected = aruco_detector.detectMarkers(gray)
```
- **corners**: Координаты углов маркеров (пиксели)
- **ids**: ID обнаруженных маркеров
- **rejected**: Отклонённые кандидаты

### 3. Оценка позы (solvePnP)
```python
success, rvec, tvec = cv2.solvePnP(
    obj_points,      # 3D точки маркера в его системе координат
    corners,         # 2D точки на изображении
    camera_matrix,   # Матрица камеры (из CameraInfo)
    dist_coeffs,     # Коэффициенты дисторсии
    flags=cv2.SOLVEPNP_IPPE_SQUARE
)
```

### 4. Вычисление ориентации
```python
rotation_matrix, _ = cv2.Rodrigues(rvec)
roll, pitch, yaw = rotation_to_euler(rotation_matrix)
```

## 📋 Параметры конфигурации

### Основные параметры
| Параметр | Значение | Описание |
|----------|----------|----------|
| `marker_size` | 0.07 м | Физический размер ArUco маркера |
| `aruco_dict` | DICT_6X6_250 | Словарь ArUco маркеров |
| `camera_topic` | /camera/image | Топик изображения камеры |
| `publish_visualization` | true | Публикация визуализации |

### Параметры камеры (автоматически из CameraInfo)
- **Разрешение**: 1920×1080 пикселей
- **Focal Length**: fx=2270.6, fy=2270.6
- **Principal Point**: cx=960, cy=540
- **Distortion**: Автоматически из CameraInfo

## ⚙️ Требования к маркерам

### Технические характеристики
- **Словарь**: DICT_6X6_250 (ArUco)
- **Размер**: 0.07 метра (70 мм)
- **Контрастность**: Белый фон, чёрный паттерн
- **Освещение**: Равномерное, без бликов
- **Угол обзора**: Рекомендуется < 45° от нормали

### Генерация маркеров

```python
import cv2

aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
marker_image = cv2.aruco.generateImageMarker(aruco_dict, id=0, sidePixels=200)
cv2.imwrite('marker_0.png', marker_image)
```

## 🚀 Производительность

### Характеристики
- **Частота обработки**: ~8 FPS (зависит от камеры)
- **Задержка детекции**: <50 мс на кадр
- **Максимальное количество маркеров**: Нет ограничений (протестировано до 5)
- **Точность позиционирования**: ±5 см при высоте 3м
- **Дальность детекции**: До 10-15м (зависит от размера маркера)

### Оптимизация
Для отключения визуализации (↑ производительность):
```bash
python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p publish_visualization:=false
```

## 🔍 Отладка и диагностика

### Проверка топиков
```bash
# Список топиков
ros2 topic list | grep beacon

# Частота публикации
ros2 topic hz /beacon_detector/drone_pose

# Просмотр данных
ros2 topic echo /beacon_detector/detections
```

### Просмотр изображения с детекциями
```bash
# В RViz: Add → Image → Topic: /beacon_detector/image_with_detections

# Или через rqt
ros2 run rqt_image_view rqt_image_view /beacon_detector/image_with_detections
```

### Логи ноды
При обнаружении маркеров выводится (каждые 30 кадров):
```
✓ Обнаружено маркеров: 5
  ID 0: X=+1.59м Y=+0.20м Z=3.10м Dist=3.28м
  ID 1: X=+1.33м Y=+0.35м Z=3.02м Dist=3.20м
  ...
```

### Частые проблемы

**1. Маркеры не детектируются**
- Проверьте словарь ArUco (должен быть DICT_6X6_250)
- Убедитесь в правильности размера маркера
- Проверьте освещение и контрастность

**2. Неточная высота**
- Измерьте реальный размер маркера в Gazebo
- Подберите параметр `marker_size` экспериментально
- Формула: `новый_размер = старый × (текущая_Z / желаемая_Z)`

**3. Ошибка NumPy**
```bash
pip3 install "numpy<2"  # Откат на версию 1.x
```

## 📚 Дополнительные материалы

### Полезные ссылки
- [ArUco маркеры в OpenCV](https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html)
- [ROS 2 Humble документация](https://docs.ros.org/en/humble/)
- [cv_bridge туториал](https://github.com/ros-perception/vision_opencv)
- [ArduPilot Gazebo](https://ardupilot.org/dev/docs/sitl-with-gazebo.html)

## 🤝 Участие в разработке

### Планы развития
- [ ] Поддержка AprilTag маркеров
- [ ] Калман-фильтр для сглаживания позиции
- [ ] Интеграция с системой управления дроном
- [ ] 3D визуализация маркеров в RViz
- [ ] Автоматическая калибровка камеры
- [ ] Поддержка множественных камер

## 📄 Лицензия

MIT License - свободное использование для учебных и коммерческих целей.

## 👥 Авторы

Проект разработан в рамках курса по визуальной одометрии для автономных дронов.

---

**Версия**: 1.0.0  
**Дата**: Ноябрь 2025  
**ROS 2**: Humble Hawksbill  
**Python**: 3.10.12  
**OpenCV**: 4.12.0
