import cv2
from ultralytics import YOLO
import numpy as np
from PIL import Image

CLASS_MAP = {
    0: 'a', 1: 'b', 2: 'c', 3: 'd', 4: 'e',
    5: 'f', 6: 'g', 7: 'h', 8: 'i', 9: 'j',
    10: 'k', 11: 'l', 12: 'm', 13: 'n', 14: 'o',
    15: 'p', 16: 'q', 17: 'r', 18: 's', 19: 't',
    20: 'u', 21: 'v', 22: 'w', 23: 'x', 24: 'y',
    25: 'z', 26: '*', 27: '#'
}

NUMBER_MAP = {
    'a': '1', 'b': '2', 'c': '3', 'd': '4', 'e': '5',
    'f': '6', 'g': '7', 'h': '8', 'i': '9', 'j': '0'
}

def group_boxes_into_lines_with_spaces(boxes, y_tolerance_ratio=0.5):
    processed_boxes = []
    for box in boxes:
        x1, y1, x2, y2, cls_id = box
        x_center = (x1 + x2) / 2
        y_center = (y1 + y2) / 2
        width = x2 - x1
        height = y2 - y1
        processed_boxes.append({
            'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2,
            'x_center': x_center, 'y_center': y_center,
            'width': width, 'height': height,
            'cls_id': cls_id
        })

    processed_boxes.sort(key=lambda b: (b['y_center'], b['x_center']))
    lines = []
    current_line = [processed_boxes[0]]

    for i in range(1, len(processed_boxes)):
        prev = current_line[-1]
        curr = processed_boxes[i]
        y_diff = abs(curr['y_center'] - prev['y_center'])
        tolerance = prev['height'] * y_tolerance_ratio

        if y_diff <= tolerance:
            current_line.append(curr)
        else:
            lines.append(current_line)
            current_line = [curr]

    lines.append(current_line)

    final_lines = []
    for line in lines:
        line.sort(key=lambda b: b['x1'])

        char_line = []
        prev_x2 = None
        prev_width = None
        capitalize_next = False
        number_mode = False

        for box in line:
            x1, x2, cls_id = box['x1'], box['x2'], box['cls_id']
            width = box['width']

            # Cek jarak antar karakter untuk menentukan spasi
            insert_space = False
            if prev_x2 is not None and prev_width is not None and (x1 - prev_x2) > prev_width :
                insert_space = True
                char_line.append(' ')
                number_mode = False  # Matikan mode angka saat spasi

            if cls_id == 26:  # Uppercase indicator
                capitalize_next = True
                prev_x2 = x2
                prev_width = width
                continue

            if cls_id == 27:  # Number indicator
                number_mode = True
                prev_x2 = x2
                prev_width = width
                continue

            char = CLASS_MAP.get(cls_id, '?')

            if number_mode:
                char = NUMBER_MAP.get(char, '?')
            elif capitalize_next:
                char = char.upper()
                capitalize_next = False

            char_line.append(char)
            prev_x2 = x2
            prev_width = width

        number_mode = False  # Pastikan reset setelah satu baris
        final_lines.append(char_line)

    return final_lines

def detect_braille(image):
    model = YOLO("best.pt")
    results = model.predict(source=image, conf=0.42, iou=0.7, save=False)[0]

    boxes = []

    for box in results.boxes:
        cls_id = int(box.cls[0].item())
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        boxes.append((x1, y1, x2, y2, cls_id))

    image_with_boxes = results.plot()

    # Susun hasil teks dari deteksi
    lines = group_boxes_into_lines_with_spaces(boxes)
    final_text = ""
    for char_line in lines:
        final_text += ''.join(char_line) + '\n'

    return image_with_boxes, final_text


# def detect_braille(image):
#     model = YOLO("best.pt")
#     results = model.predict(source=image, conf=0.42, iou=0.6, save=False)[0]

#     boxes = []
#     overlay = image.copy()

#     for box in results.boxes:
#         cls_id = int(box.cls[0].item())
#         x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
#         boxes.append((x1, y1, x2, y2, cls_id))

#         # Isi area kotak dengan kuning transparan
#         cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 255, 255), -1)

#     # Gabungkan overlay dengan image utama
#     image = cv2.addWeighted(overlay, 0.5, image, 0.5, 0)

#     # Gambar bounding box dan teks
#     for (x1, y1, x2, y2, cls_id) in boxes:
#         char = CLASS_MAP.get(cls_id, '?')

#         # Dinamis: skala font berdasarkan tinggi kotak
#         box_height = y2 - y1
#         font_scale = max(box_height / 40.0, 0.5)  # minimal 0.5
#         thickness = max(int(box_height / 25), 1)

#         # Hitung posisi teks agar di tengah
#         text_size, _ = cv2.getTextSize(char, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
#         text_x = x1 + (x2 - x1 - text_size[0]) // 2
#         text_y = y1 + (y2 - y1 + text_size[1]) // 2

#         # Tampilkan teks
#         cv2.putText(image, char, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness)

#     # Susun hasil teks
#     lines = group_boxes_into_lines_with_spaces(boxes)
#     final_text = ""
#     for char_line in lines:
#         final_text += ''.join(char_line) + '\n'

#     return image, final_text


