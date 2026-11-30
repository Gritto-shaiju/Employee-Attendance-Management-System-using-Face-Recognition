import cv2
import numpy as np
from keras_facenet import FaceNet
from numpy.linalg import norm
import pickle
import os

face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
embedder = FaceNet()

def detect_face(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5,minSize=(80, 80))
    return faces

def get_embedding(face):
    face = cv2.resize(face, (160, 160))
    face = face.astype('float32')
    return embedder.embeddings([face])[0]

def register_faces():
    empedded_dict = {}
    folder = r"C:\Users\gritt\Desktop\mini_project\attendance_system_face\attendance_app\register_images"
    
    for file in os.listdir(folder):
        if file.lower().endswith((".jpg", ".png", ".jpeg",".wbmp")):
            name = file.split(".")[0]
            img = cv2.imread(os.path.join(folder, file))
    
            faces = detect_face(img)
            if len(faces) == 0:
                continue
    
            x, y, w, h = faces[0]
            face = img[y:y+h, x:x+w]
    
            embedding = get_embedding(face)
            empedded_dict[name] = embedding
            print("Registered:", name)
    
    with open("faces.pkl", "wb") as f:
        pickle.dump(empedded_dict, f)


def face_attendance():
    with open("faces.pkl", "rb") as f:
        database = pickle.load(f)
    face_list = []
    video = cv2.VideoCapture(0)
    
    def recognize(emb, db, threshold=0.9):
        min_dist = 999
        identity = "Unknown"
    
        for name, db_emb in db.items():
            dist = norm(emb - db_emb)
            if dist < min_dist:
                min_dist = dist
                identity = name
    
        if min_dist < threshold:
            return identity
        return "Unknown"
    
    while True:
        suc, frame = video.read()
        faces = detect_face(frame)
    
        for (x, y, w, h) in faces:
            face = frame[y:y+h, x:x+w]
            emb = get_embedding(face)
            name = recognize(emb, database)
            if name != "Unknown":
                face_list.append(name)

    
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
            cv2.putText(frame, name, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)
    
        cv2.imshow("attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if len(face_list) >= 10:
            break
        # if face_list == []:
        #     return "Unknown"
    final_name = max(set(face_list), key = face_list.count)
    video.release()
    cv2.destroyAllWindows()
    
    return final_name
    
# register_faces()