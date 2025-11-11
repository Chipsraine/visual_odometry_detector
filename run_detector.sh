#!/bin/bash
# Скрипт быстрого запуска детектора с настраиваемым размером маркера

# Размер маркера по умолчанию (в метрах)
MARKER_SIZE=${1:-0.07}

echo "=================================="
echo "🚁 Запуск Beacon Detector"
echo "=================================="
echo "Размер маркера: ${MARKER_SIZE}м"
echo ""

# Переход в директорию проекта
cd ~/ros2_ws/src/visual_odometry_detector

# Загрузка ROS 2
source /opt/ros/humble/setup.bash

# Добавление в PYTHONPATH
export PYTHONPATH=$PYTHONPATH:~/ros2_ws/src/visual_odometry_detector

# Запуск с параметром
python3 visual_odometry_detector/beacon_detector_node.py --ros-args -p marker_size:=${MARKER_SIZE}
