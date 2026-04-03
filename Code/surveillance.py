from tkinter import *
from tkinter import simpledialog, messagebox
from PIL import Image, ImageTk
import cv2
import torch
import numpy as np
from facenet_pytorch import InceptionResnetV1, MTCNN
import pickle
import threading
import queue
import mysql.connector  # <-- Database connector

# -----------------------------#
# MySQL Configuration
# -----------------------------#
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Admin7017@',  # Based on previous usage
    'database': 'criminal_db'
}
# -----------------------------#

# -----------------------------#
# Load embeddings
# -----------------------------#
embeddings_path = 'Code/embeddings.pkl'  # Adjust path
try:
    with open(embeddings_path, 'rb') as f:
        embeddings_dict = pickle.load(f)
except FileNotFoundError:
    print(f"❌ ERROR: Embeddings file not found at {embeddings_path}.")
    exit()

device = 'cuda' if torch.cuda.is_available() else 'cpu'
print(f"Using device: {device}")

# Recognition model
model = InceptionResnetV1(pretrained='vggface2').eval().to(device)

# Face detection
mtcnn = MTCNN(keep_all=True, device=device,
              image_size=160, margin=20, min_face_size=10)

RECOGNITION_THRESHOLD = 0.55
BUFFER_SIZE = 5
recognition_buffer = {}

# Normalize embeddings


def normalize(vec):
    return vec / (np.linalg.norm(vec) + 1e-10)


mean_embeddings = {}
for person, embeds_list in embeddings_dict.items():
    person_embeds_array = np.vstack([e.flatten() for e in embeds_list])
    mean_embeddings[person] = normalize(np.mean(person_embeds_array, axis=0))

print(f"✅ Loaded embeddings for {len(mean_embeddings)} people.")

# -----------------------------#
# Face recognition
# -----------------------------#


def recognize_faces(frame_rgb):
    results = []
    small_frame = cv2.resize(frame_rgb, (320, 180))
    boxes, _ = mtcnn.detect(small_frame)
    if boxes is None or len(boxes) == 0:
        return results

    face_tensors = mtcnn.extract(small_frame, boxes, None)
    if face_tensors is None or face_tensors.ndim not in [3, 4]:
        return results

    if face_tensors.ndim == 3:
        face_tensors = face_tensors.unsqueeze(0)

    face_tensors = torch.nn.functional.interpolate(
        face_tensors, size=(160, 160), mode='bilinear').to(device)

    with torch.no_grad():
        embeddings = model(face_tensors).cpu().numpy()

    for i, (box, embedding) in enumerate(zip(boxes, embeddings)):
        probe_embedding = normalize(embedding.flatten())
        max_sim = -1
        identity = "Unknown"

        for person, mean_emb in mean_embeddings.items():
            sim = np.dot(probe_embedding, mean_emb)
            if sim > max_sim:
                max_sim = sim
                identity = person

        if max_sim < RECOGNITION_THRESHOLD:
            identity = "Unknown"

        face_id = i
        if face_id not in recognition_buffer:
            recognition_buffer[face_id] = []
        recognition_buffer[face_id].append(identity)
        if len(recognition_buffer[face_id]) > BUFFER_SIZE:
            recognition_buffer[face_id].pop(0)

        identity_smoothed = max(
            set(recognition_buffer[face_id]), key=recognition_buffer[face_id].count)

        x_scale = frame_rgb.shape[1] / small_frame.shape[1]
        y_scale = frame_rgb.shape[0] / small_frame.shape[0]
        x_min = max(0, int(box[0] * x_scale))
        y_min = max(0, int(box[1] * y_scale))
        x_max = min(frame_rgb.shape[1], int(box[2] * x_scale))
        y_max = min(frame_rgb.shape[0], int(box[3] * y_scale))

        results.append(([x_min, y_min, x_max, y_max],
                        identity_smoothed, float(max_sim)))
    return results


# -----------------------------#
# Threaded processing
# -----------------------------#
frame_queue = queue.Queue(maxsize=2)
result_queue = queue.Queue(maxsize=2)


def process_frame_thread():
    while True:
        frame_rgb = frame_queue.get()
        if frame_rgb is None:
            break
        results = recognize_faces(frame_rgb)
        if not result_queue.full():
            result_queue.put((frame_rgb, results))


threading.Thread(target=process_frame_thread, daemon=True).start()

# -----------------------------#
# Surveillance GUI
# -----------------------------#


class Surveillance:
    def __init__(self, root):
        self.root = root
        self.root.state("zoomed")
        self.root.title("Criminal Detection - Surveillance System")

        self.db_connection = None
        self.db_cursor = None
        self.connect_db()

        self.bg_color = "#f0f0f0"
        self.frame_bg = "#ffffff"
        self.text_color = "#0a192f"

        self.cameras = []
        self.frame_count = 0

        self.main_frame = Frame(self.root, bg=self.bg_color)
        self.main_frame.pack(fill=BOTH, expand=1)

        self.create_header()
        self.back_button()
        self.grid_section()
        self.create_details_section()

        self.add_camera(index=0)

        self.root.after(33, self.update_frames)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ------------------- Database Handling -------------------#
    def connect_db(self):
        try:
            self.db_connection = mysql.connector.connect(**DB_CONFIG)
            self.db_cursor = self.db_connection.cursor(dictionary=True)
            print("✅ Successfully connected to MySQL database.")
        except mysql.connector.Error as err:
            messagebox.showerror(
                "Database Error", f"Failed to connect to MySQL: {err}. Please ensure the server is running and credentials are correct.")
            self.db_connection = None
            self.db_cursor = None

    def fetch_and_format_details(self, ref_id: int, similarity: float) -> str:
        if not self.db_connection:
            return f"Known person detected (ID: {ref_id}), but database connection is unavailable."

        try:
            sql = "SELECT * FROM criminals WHERE ref_id = %s"
            self.db_cursor.execute(sql, (ref_id,))
            record = self.db_cursor.fetchone()

            if record:
                details = f"*** 🚨 CRIMINAL IDENTIFIED 🚨 ***\n"
                details += f"--------------------------------------------------\n"
                details += f" Similarity Score: {similarity:.2f}\n"
                details += f" Name: {record['Name']}\n"
                details += f" Reference ID: {record['ref_id']}\n"
                details += f"--------------------------------------------------\n"
                details += f" Crime Type: {record['Crime_type']}\n"
                details += f" Status: {record['Status']}\n"
                details += f" Birth Date: {record['Birth_date']}\n"
                details += f" Height/Weight: {record['Height_cm']}cm / {record['Weight_kg']}kg\n"
                details += f" Special Marks: {record['Special_marks']}\n"
                details += f"\n Description:\n{ record['Description']}\n"
                return details
            else:
                return f"Person detected (ID: {ref_id}), but no matching criminal record found in the database."

        except mysql.connector.Error as err:
            return f"Database Query Error: Failed to retrieve details: {err}"

    # ------------------- GUI Elements -------------------#
    def create_header(self):
        header = Label(self.main_frame, text="🔒 Criminal Detection - Surveillance System",
                       font=("Verdana", 20, "bold"), bg=self.bg_color, fg=self.text_color, pady=15)
        header.pack(fill=X)

    def back_button(self):
        btn = Button(self.main_frame, text="⏮", font=("Verdana", 30, "bold"), border=0, bg=self.bg_color,
                     activebackground=self.bg_color, cursor="hand2", command=self.go_back)
        btn.place(x=10, y=10)

    def go_back(self):
        for cam in getattr(self, 'cameras', []):
            cap = cam.get('cap')
            if cap and cap.isOpened():
                cap.release()
        if 'frame_queue' in globals():
            frame_queue.put(None)
        if getattr(self, 'db_connection', None):
            self.db_connection.close()
        if hasattr(self, 'frame'):
            self.frame.destroy()
        if hasattr(self, 'main_frame'):
            self.main_frame.destroy()
        try:
            from main_display import Main_Screen
            Main_Screen(self.root)
        except ImportError:
            print("Warning: main_display.py not found. Skipping screen switch.")

    def grid_section(self):
        main_grid = Frame(self.main_frame, bg=self.bg_color)
        main_grid.pack(fill=BOTH, expand=1, padx=20, pady=20)

        self.left_canvas = Canvas(
            main_grid, bg=self.bg_color, highlightthickness=0)
        self.left_scrollbar = Scrollbar(
            main_grid, orient=VERTICAL, command=self.left_canvas.yview)
        self.left_scrollbar.pack(side=LEFT, fill=Y)
        self.left_canvas.pack(side=LEFT, fill=BOTH, expand=1)
        self.left_canvas.configure(yscrollcommand=self.left_scrollbar.set)

        self.left_frame = Frame(self.left_canvas, bg=self.bg_color)
        self.left_window = self.left_canvas.create_window(
            (0, 0), window=self.left_frame, anchor="nw")
        self.left_frame.bind("<Configure>", lambda e: self.left_canvas.configure(
            scrollregion=self.left_canvas.bbox("all")))

        self.left_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.left_canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.left_canvas.bind_all("<Button-5>", self._on_mousewheel)

        self.right_frame = Frame(main_grid, bg=self.frame_bg, width=700)
        self.right_frame.pack(side=RIGHT, fill=Y, padx=(20, 0))
        self.right_frame.pack_propagate(False)

    def _on_mousewheel(self, event):
        if event.num == 4:
            self.left_canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.left_canvas.yview_scroll(1, "units")
        else:
            self.left_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def create_camera_frame(self, parent, cam_number):
        border_frame = Frame(parent, bg="#000000", bd=2, relief=SOLID)
        border_frame.pack(fill=X, padx=15, pady=10)
        inner_frame = Frame(border_frame, bg=self.frame_bg)
        inner_frame.pack(fill=BOTH, expand=1, padx=2, pady=2)

        video_label = Label(inner_frame, bg=self.frame_bg)
        video_label.pack(fill=BOTH, expand=1)

        cam_label = Label(inner_frame, text=f"Camera {cam_number+1}", bg="#000000", fg="#fff",
                          font=("Verdana", 11, "bold"), padx=6, pady=3)
        cam_label.place(in_=video_label, relx=0.02, rely=0.02, anchor="nw")

        remove_btn = Button(inner_frame, text="✖", font=("Verdana", 10, "bold"),
                            bg="#ff4c4c", fg="#fff", bd=0, activebackground="#ff6666",
                            cursor="hand2", command=lambda: self.remove_camera(video_label, border_frame))
        remove_btn.place(in_=video_label, relx=0.98, rely=0.02, anchor="ne")

        return video_label, border_frame

    def add_camera(self, index=None):
        cam_number = len(self.cameras)
        video_label, border_frame = self.create_camera_frame(
            self.left_frame, cam_number)

        if index is None:
            cam_index = simpledialog.askstring(
                "Camera Index", f"Enter camera index for camera {cam_number+1}:")
            if cam_index is None:
                border_frame.destroy()
                return
            try:
                cam_index = int(cam_index)
            except ValueError:
                messagebox.showerror(
                    "Invalid Input", "Please enter a numeric camera index.")
                border_frame.destroy()
                return
        else:
            cam_index = index

        if cam_index == 0 and cam_number > 0:
            messagebox.showerror(
                "Invalid Camera", "Index 0 is reserved for the laptop webcam.")
            border_frame.destroy()
            return

        cap = cv2.VideoCapture(cam_index)
        if not cap.isOpened():
            messagebox.showerror(
                "Camera Error", f"Camera {cam_index} not found or not attached.")
            border_frame.destroy()
            return

        self.cameras.append({'cap': cap, 'video_label': video_label,
                            'border_frame': border_frame, 'index': cam_index})

        if hasattr(self, 'add_btn'):
            self.add_btn.destroy()
        self.add_btn = Button(self.left_frame, text="+ Add Camera", font=("Verdana", 14, "bold"),
                              bg="#e0e0e0", fg=self.text_color, activebackground="#d0d0d0",
                              activeforeground=self.text_color, cursor="hand2", command=self.add_camera)
        self.add_btn.pack(pady=10)

    def remove_camera(self, video_label, border_frame):
        for i, cam in enumerate(self.cameras):
            if cam['video_label'] == video_label:
                if cam['cap'].isOpened():
                    cam['cap'].release()
                self.cameras.pop(i) 
                break
        border_frame.destroy()
        self.renumber_cameras()

    def renumber_cameras(self):
        for idx, cam in enumerate(self.cameras):
            for widget in cam['border_frame'].winfo_children():
                for sub in widget.winfo_children():
                    if isinstance(sub, Label) and sub.cget("text").startswith("Camera"):
                        sub.config(text=f"Camera {idx+1}")

    def create_details_section(self):
        title = Label(self.right_frame, text="Person Details", bg=self.frame_bg, fg=self.text_color,
                      font=("Verdana", 18, "bold"), pady=10)
        title.pack(anchor="n")

        self.details_text = Text(self.right_frame, bg="#f8f8f8", fg=self.text_color,
                                 font=("Verdana", 12), width=40, height=25)
        self.details_text.pack(fill=BOTH, expand=1, padx=10, pady=10)
        self.details_text.insert(END, "Awaiting face detection...\n")
        self.details_text.config(state=DISABLED)

    def update_person_details(self, info):
        self.details_text.config(state=NORMAL)
        self.details_text.delete(1.0, END)
        self.details_text.insert(END, info)
        self.details_text.config(state=DISABLED)

    # ------------------- Frame Update -------------------#
    def update_frames(self):
        self.frame_count += 1

        for cam in self.cameras:
            cap = cam['cap']
            video_label = cam['video_label']
            if cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    continue
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                if self.frame_count % 2 == 0 and not frame_queue.full():
                    frame_queue.put(frame_rgb)

                if not result_queue.empty():
                    processed_frame, results = result_queue.get()
                    person_infos = []  # Accumulate all detected people

                    for box, identity, similarity in results:
                        x_min, y_min, x_max, y_max = box

                        if identity != "Unknown":
                            info = self.fetch_and_format_details(
                                identity, similarity)
                            person_infos.append(info)
                            display_name = info.split('\n')[3].replace(
                                'Name: ', '') if "Name:" in info else f"ID {identity}"
                            color = (0, 255, 0)
                            label = f"{display_name} ({similarity:.2f})"
                        else:
                            color = (0, 165, 255)
                            label = "Unknown"

                        cv2.rectangle(processed_frame,
                                      (x_min, y_min), (x_max, y_max), color, 2)
                        cv2.putText(processed_frame, label, (x_min, y_min-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                    info_to_display = "\n\n".join(
                        person_infos) if person_infos else "No person detected yet...\n"
                    self.update_person_details(info_to_display)

                    display_frame = cv2.resize(processed_frame, (720, 370))
                    img = ImageTk.PhotoImage(Image.fromarray(display_frame))
                    video_label.config(image=img)
                    video_label.image = img

        self.root.after(33, self.update_frames)

    # ------------------- Cleanup -------------------#
    def on_close(self):
        for cam in self.cameras:
            if cam['cap'].isOpened():
                cam['cap'].release()
        frame_queue.put(None)
        if self.db_connection:
            self.db_connection.close()
        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    app = Surveillance(root)
    root.mainloop()
 