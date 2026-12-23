import cv2

def get_camera_indices(max_devices=10):
    availavble = []
    
    for i in range(max_devices):
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            availavble.append(i)
            cap.release()
        
    return availavble

print("利用可能なカメラID:", get_camera_indices())