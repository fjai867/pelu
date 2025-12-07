import cv2

# Ruta al video
video_path = 'C:\\Users\\fjai8\\Downloads\\3327058-hd_1920_1080_24fps.mp4'

# Cargar el video
cap = cv2.VideoCapture(video_path)

# Crear el sustractor de fondo
fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=100, detectShadows=True)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Redimensionar para procesar más rápido
    frame = cv2.resize(frame, (640, 480))

    # Aplicar sustracción de fondo
    fgmask = fgbg.apply(frame)

    # Limpiar la máscara
    _, fgmask = cv2.threshold(fgmask, 244, 255, cv2.THRESH_BINARY)
    fgmask = cv2.erode(fgmask, None, iterations=2)
    fgmask = cv2.dilate(fgmask, None, iterations=2)

    # Encontrar contornos
    contours, _ = cv2.findContours(fgmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:
        # Filtrar por área mínima para evitar ruido
        if cv2.contourArea(cnt) > 1500:
            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            # Aquí podrías guardar la silueta o analizar la forma

    # Mostrar resultados
    cv2.imshow('Frame', frame)
    cv2.imshow('Mascara', fgmask)

    if cv2.waitKey(30) & 0xFF == 27:  # Presiona ESC para salir
        break

cap.release()
cv2.destroyAllWindows()