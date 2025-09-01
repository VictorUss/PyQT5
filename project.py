import sys
import json
import os
from datetime import datetime
from PIL import Image, ImageFilter, ImageOps
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTextEdit, QPushButton, QFileDialog,
                             QLabel, QMessageBox, QScrollArea, QSizePolicy)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt

class ImageProcessor:
    """Класс для обработки изображений"""
    
    @staticmethod
    def apply_grayscale(image_path):
        """Применение черно-белого фильтра"""
        try:
            image = Image.open(image_path)
            grayscale_image = ImageOps.grayscale(image)
            return grayscale_image
        except Exception as e:
            print(f"Ошибка при применении черно-белого фильтра: {e}")
            return None
    
    @staticmethod
    def apply_blur(image_path, radius=2):
        """Применение размытия"""
        try:
            image = Image.open(image_path)
            blurred_image = image.filter(ImageFilter.GaussianBlur(radius))
            return blurred_image
        except Exception as e:
            print(f"Ошибка при применении размытия: {e}")
            return None
    
    @staticmethod
    def apply_sharpen(image_path):
        """Применение резкости"""
        try:
            image = Image.open(image_path)
            sharpened_image = image.filter(ImageFilter.SHARPEN)
            return sharpened_image
        except Exception as e:
            print(f"Ошибка при применении резкости: {e}")
            return None
    
    @staticmethod
    def crop_image(image_path, box):
        """Обрезка изображения"""
        try:
            image = Image.open(image_path)
            cropped_image = image.crop(box)
            return cropped_image
        except Exception as e:
            print(f"Ошибка при обрезке изображения: {e}")
            return None

class NoteApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_image_path = None
        self.processed_image = None
        self.initUI()
        self.load_notes()
        
    def initUI(self):
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle('Приложение для заметок с фото')
        self.setGeometry(100, 100, 800, 600)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Текстовое поле для заметки
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Введите текст заметки...")
        main_layout.addWidget(self.text_edit)
        
        # Область для отображения изображения
        self.image_label = QLabel("Изображение не выбрано")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumHeight(200)
        self.image_label.setStyleSheet("border: 1px solid gray;")
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        main_layout.addWidget(self.image_label)
        
        # Кнопки для работы с изображениями
        image_buttons_layout = QHBoxLayout()
        
        self.add_photo_btn = QPushButton("Добавить фото")
        self.add_photo_btn.clicked.connect(self.add_photo)
        image_buttons_layout.addWidget(self.add_photo_btn)
        
        self.grayscale_btn = QPushButton("Черно-белый")
        self.grayscale_btn.clicked.connect(self.apply_grayscale)
        self.grayscale_btn.setEnabled(False)
        image_buttons_layout.addWidget(self.grayscale_btn)
        
        self.blur_btn = QPushButton("Размытие")
        self.blur_btn.clicked.connect(self.apply_blur)
        self.blur_btn.setEnabled(False)
        image_buttons_layout.addWidget(self.blur_btn)
        
        self.sharpen_btn = QPushButton("Резкость")
        self.sharpen_btn.clicked.connect(self.apply_sharpen)
        self.sharpen_btn.setEnabled(False)
        image_buttons_layout.addWidget(self.sharpen_btn)
        
        main_layout.addLayout(image_buttons_layout)
        
        # Кнопка сохранения
        self.save_btn = QPushButton("Сохранить заметку")
        self.save_btn.clicked.connect(self.save_note)
        main_layout.addWidget(self.save_btn)
        
    def add_photo(self):
        """Добавление фотографии"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", "", 
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            self.current_image_path = file_path
            self.display_image(file_path)
            self.enable_image_buttons(True)
    
    def display_image(self, image_path):
        """Отображение изображения"""
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            # Масштабирование изображения для отображения
            scaled_pixmap = pixmap.scaled(400, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled_pixmap)
            self.image_label.setText("")
    
    def enable_image_buttons(self, enabled):
        """Включение/выключение кнопок обработки изображений"""
        self.grayscale_btn.setEnabled(enabled)
        self.blur_btn.setEnabled(enabled)
        self.sharpen_btn.setEnabled(enabled)
    
    def apply_grayscale(self):
        """Применение черно-белого фильтра"""
        if self.current_image_path:
            processed_image = ImageProcessor.apply_grayscale(self.current_image_path)
            if processed_image:
                self.save_processed_image(processed_image)
    
    def apply_blur(self):
        """Применение размытия"""
        if self.current_image_path:
            processed_image = ImageProcessor.apply_blur(self.current_image_path)
            if processed_image:
                self.save_processed_image(processed_image)
    
    def apply_sharpen(self):
        """Применение резкости"""
        if self.current_image_path:
            processed_image = ImageProcessor.apply_sharpen(self.current_image_path)
            if processed_image:
                self.save_processed_image(processed_image)
    
    def save_processed_image(self, processed_image):
        """Сохранение обработанного изображения"""
        try:
            # Создаем папку для изображений, если ее нет
            if not os.path.exists('note_images'):
                os.makedirs('note_images')
            
            # Генерируем уникальное имя файла
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_image_path = f"note_images/processed_{timestamp}.jpg"
            
            # Сохраняем изображение
            processed_image.save(new_image_path, 'JPEG')
            
            # Обновляем текущий путь и отображаем изображение
            self.current_image_path = new_image_path
            self.display_image(new_image_path)
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить обработанное изображение: {e}")
    
    def save_note(self):
        """Сохранение заметки"""
        note_text = self.text_edit.toPlainText().strip()
        
        if not note_text and not self.current_image_path:
            QMessageBox.warning(self, "Предупреждение", "Заметка не может быть пустой!")
            return
        
        # Подготавливаем данные для сохранения
        note_data = {
            "text": note_text,
            "image": self.current_image_path if self.current_image_path else None
        }
        
        # Загружаем существующие заметки
        notes = self.load_existing_notes()
        notes.append(note_data)
        
        # Сохраняем в JSON
        try:
            with open('notes.json', 'w', encoding='utf-8') as f:
                json.dump(notes, f, ensure_ascii=False, indent=2)
            
            QMessageBox.information(self, "Успех", "Заметка успешно сохранена!")
            self.clear_form()
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить заметку: {e}")
    
    def load_existing_notes(self):
        """Загрузка существующих заметок"""
        try:
            if os.path.exists('notes.json'):
                with open('notes.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Ошибка при загрузке заметок: {e}")
            return []
    
    def load_notes(self):
        """Загрузка заметок при запуске (для демонстрации)"""
        notes = self.load_existing_notes()
        print(f"Загружено {len(notes)} заметок")
    
    def clear_form(self):
        """Очистка формы"""
        self.text_edit.clear()
        self.current_image_path = None
        self.image_label.clear()
        self.image_label.setText("Изображение не выбрано")
        self.enable_image_buttons(False)

def main():
    app = QApplication(sys.argv)
    
    # Создаем необходимые папки
    if not os.path.exists('note_images'):
        os.makedirs('note_images')
    
    window = NoteApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()