# Используем официальный образ NVIDIA с поддержкой CUDA 12.1 и Ubuntu 22.04
FROM nvidia/cuda:12.1.1-runtime-ubuntu22.04

# Установка системных зависимостей для Python, OpenCV и EasyOCR
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Настройка системной кодировки UTF-8 внутри Linux-контейнера
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONUNBUFFERED=1

# Установка рабочей директории в контейнере
WORKDIR /app

# Копирование и установка зависимостей Python
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Копирование всех исходных файлов проекта
COPY . .

# Команда по умолчанию при запуске контейнера (пакетная обработка)
CMD ["python3", "main.py"]
