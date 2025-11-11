# 🚀 Quick Start Guide - Visual Odometry Detector

Быстрое руководство по запуску детектора ArUco маркеров для дрона.

## 📋 Предварительные требования

- Ubuntu 22.04
- ROS 2 Humble
- Python 3.10
- Gazebo с ArduPilot

## ⚡ Установка (5 минут)

### 1. Установка зависимостей

```bash
# Системные пакеты
sudo apt update
sudo apt install -y ros-humble-cv-bridge ros-humble-image-transport \
                     ros-humble-vision-msgs ros-humble-sensor-msgs

# Python пакеты (ВАЖНО: NumPy версии 1.x)
pip3 install opencv-python opencv-contrib-python
pip3 install "numpy<2"
```

### 2. Клонирование репозитория

```bash
# Создание workspace
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

# Клонирование проекта
git clone https://github.com/your-username/visual_odometry_detector.git
cd visual_odometry_detector
```

### 3. Настройка структуры

```bash
# Убедитесь, что структура правильная:
cd ~/ros2_ws/src/visual_odometry_detector
ls -la

# Должны быть:
# visual_odometry_detector/  (папка с Python файлами)
# ├── __init__.py
# ├── beacon_detector.py
# └── beacon_detector_node.py
# launch/
# config/
# setup.py
# package.xml
```

## 🎮 Запуск системы

### Терминал 1: Запуск Gazebo с дроном

```bash
# Запуск симуляции с RViz
ros2 launch ardupilot_gz_bringup iris_runway.launch.py rviz:=true use_gz_tf:=true
```

**Что происходит:**
- Запускается Gazebo с моделью дрона Iris
- Открывается RViz для визуализации
- Открывается QGroundControl для управления
- Публикуется топик `/camera/image` с видео камеры

**Ожидаемый результат:**
- Окно Gazebo с дроном на взлётной полосе
- Окно RViz с визуализацией
- Окно QGroundControl

---

### Терминал 2: Запуск детектора ArUco

#### Вариант 1: Быстрый запуск с параметрами по умолчанию

```bash
cd ~/ros2_ws/src/visual_odometry_detector
source /opt/ros/humble/setup.bash
export PYTHONPATH=$PYTHONPATH:~/ros2_ws/src/visual_odometry_detector

python3 visual_odometry_detector/beacon_detector_node.py
```

#### Вариант 2: Запуск с пользовательским размером маркера

```bash
cd ~/ros2_ws/src/visual_odometry_detector
source /opt/ros/humble/setup.bash
export PYTHONPATH=$PYTHONPATH:~/ros2_ws/src/visual_odometry_detector

# Размер маркера 0.07м (по умолчанию для нашей симуляции)
python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=0.07
```

#### Вариант 3: Использование скрипта запуска

```bash
cd ~/ros2_ws/src/visual_odometry_detector
chmod +x run_detector.sh

# Запуск с размером 0.07м
./run_detector.sh 0.07

# Или с другим размером
./run_detector.sh 0.10
```

**Ожидаемый вывод:**
```
======================================================================
🚁 BEACON DETECTOR NODE - Запуск
======================================================================
Размер маркера: 0.07м
Топик камеры: /camera/image
Визуализация: Включена
✓ Детектор ArUco инициализирован
  OpenCV версия: 4.12.0
  Размер маркера: 0.07м
  Словарь: DICT_6X6_250
✓ Нода готова к работе!
  Ожидание изображений с камеры...
======================================================================
✓ Параметры камеры получены из CameraInfo
  Разрешение: 1920x1080
  Focal length: fx=2270.6, fy=2270.6
```

**Если маркеры обнаружены:**
```
✓ Обнаружено маркеров: 5
  ID 0: X=+1.59м Y=+0.20м Z=3.10м Dist=3.28м
  ID 1: X=+1.33м Y=+0.35м Z=3.02м Dist=3.20м
  ID 2: X=+1.43м Y=-0.06м Z=3.08м Dist=3.22м
  ID 3: X=+1.85м Y=+0.04м Z=3.10м Dist=3.41м
  ID 4: X=+1.77м Y=+0.45м Z=3.13м Dist=3.36м
```

---

### Терминал 3: Просмотр результатов

#### Просмотр позиции дрона

```bash
# Позиция дрона в формате PoseStamped
ros2 topic echo /beacon_detector/drone_pose
```

**Пример вывода:**
```yaml
header:
  stamp:
    sec: 1762837111
    nanosec: 495705740
  frame_id: camera_link
pose:
  position:
    x: 1.59
    y: 0.20
    z: 3.10
  orientation:
    w: 1.0
```

#### Просмотр детекций в JSON

```bash
# Полная информация о всех маркерах
ros2 topic echo /beacon_detector/detections
```

**Пример вывода:**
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

#### Просмотр изображения с визуализацией

```bash
# Установить rqt_image_view если нет
sudo apt install ros-humble-rqt-image-view

# Запуск просмотрщика
ros2 run rqt_image_view rqt_image_view /beacon_detector/image_with_detections
```

---

## ⚙️ Настройка параметров

### Изменение размера маркера

Если измеренная высота не совпадает с реальной, подберите размер маркера:

```bash
# Текущая высота: 7м, нужна: 3м
# новый_размер = 0.17 × (7/3) ≈ 0.40

python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=0.40
```

### Отключение визуализации (для производительности)

```bash
python3 visual_odometry_detector/beacon_detector_node.py --ros-args \
    -p marker_size:=0.07 \
    -p publish_visualization:=false
```

### Изменение топика камеры

```bash
python3 visual_odometry_detector/beacon_detector_node.py --ros-args \
    -p camera_topic:=/другой/топик/image
```

---

## 📊 Проверка работы

### 1. Проверка топиков

```bash
# Должны быть доступны:
ros2 topic list | grep beacon

# Ожидаемый вывод:
# /beacon_detector/detections
# /beacon_detector/drone_pose
# /beacon_detector/image_with_detections
```

### 2. Проверка частоты

```bash
# Частота публикации позиции (должна быть ~8 Hz)
ros2 topic hz /beacon_detector/drone_pose

# Ожидаемый вывод:
# average rate: 7.991
```

### 3. Проверка изображения

```bash
# Проверить, что камера публикует
ros2 topic hz /camera/image

# Ожидаемый вывод:
# average rate: 8.164
```

---

## 🐛 Решение проблем

### Проблема 1: Ошибка NumPy

**Симптомы:**
```
AttributeError: _ARRAY_API not found
```

**Решение:**
```bash
pip3 install "numpy<2"
python3 -c "import numpy; print(numpy.__version__)"  # Должно быть 1.26.4
```

---

### Проблема 2: Маркеры не детектируются

**Проверка 1: Камера работает?**
```bash
ros2 topic hz /camera/image
# Если нет вывода - проблема с Gazebo/камерой
```

**Проверка 2: Маркеры в поле зрения?**
- Откройте RViz
- Добавьте Image display
- Выберите топик `/camera/image`
- Убедитесь, что маркеры видны

**Проверка 3: Правильный словарь ArUco?**
- Маркеры должны быть DICT_6X6_250
- Проверьте генерацию маркеров в Gazebo

---

### Проблема 3: Неточная высота

**Диагностика:**
```bash
# Посмотрите текущую высоту в логах детектора
# Сравните с высотой в QGroundControl
```

**Решение:**
```bash
# Подберите размер маркера
# Формула: новый_размер = текущий_размер × (измеренная_Z / желаемая_Z)

# Пример: если Z=7м, нужно Z=3м, текущий размер 0.17м
# новый = 0.17 × (7/3) = 0.40м

python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=0.40
```

---

### Проблема 4: Module not found

**Симптомы:**
```
ModuleNotFoundError: No module named 'beacon_detector'
```

**Решение:**
```bash
# Убедитесь, что PYTHONPATH настроен
cd ~/ros2_ws/src/visual_odometry_detector
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Проверьте наличие __init__.py
ls visual_odometry_detector/__init__.py
```

---

## 🎯 Команды для копирования

### Полный запуск (скопируйте все в терминал)

**Терминал 1 (Gazebo):**
```bash
ros2 launch ardupilot_gz_bringup iris_runway.launch.py rviz:=true use_gz_tf:=true
```

**Терминал 2 (Детектор):**
```bash
cd ~/ros2_ws/src/visual_odometry_detector && \
source /opt/ros/humble/setup.bash && \
export PYTHONPATH=$PYTHONPATH:~/ros2_ws/src/visual_odometry_detector && \
python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=0.07
```

**Терминал 3 (Мониторинг):**
```bash
watch -n 0.5 'ros2 topic echo /beacon_detector/drone_pose --once'
```

---

## 📚 Дополнительно

### Создание alias для быстрого запуска

Добавьте в `~/.bashrc`:

```bash
# Visual Odometry Detector
alias start_detector='cd ~/ros2_ws/src/visual_odometry_detector && source /opt/ros/humble/setup.bash && export PYTHONPATH=$PYTHONPATH:~/ros2_ws/src/visual_odometry_detector && python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=0.07'
```

Затем просто:
```bash
source ~/.bashrc
start_detector
```

---

## ✅ Checklist успешного запуска

- [ ] Gazebo запущен и виден дрон
- [ ] RViz открыт и показывает топики
- [ ] QGroundControl подключен к дрону
- [ ] Детектор запущен и выводит логи
- [ ] Маркеры видны в камере (проверить в RViz)
- [ ] В логах появляется "✓ Обнаружено маркеров: N"
- [ ] Топики публикуются (проверить через `ros2 topic hz`)

---

**Готово! Система запущена и работает!** 🎉

Для подробной информации смотрите [README.md](README.md)
