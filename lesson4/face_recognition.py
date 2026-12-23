import cv2
import time

#正面顔検出用のカスケード分類器の読み込み

cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml"
face_cascade = cv2.CascadeClassifier(cascade_path)

#Webカメラの起動
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("カメラを起動できませんでした")

while True:
    
    ret, frame = cap.read()
    
    if not ret:
        break
    
    # グレースケール変換
    frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # 顔検出
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )
    
    # 検出した顔の周りに矩形を描画
    for (x, y, w, h) in faces:
        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)
    
    cv2.imshow("Realtime Face Detection", frame)
    
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
    
cap.release()
cv2.destroyAllWindows()