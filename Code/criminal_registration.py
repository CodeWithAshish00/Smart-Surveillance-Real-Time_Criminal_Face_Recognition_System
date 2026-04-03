from tkinter import *
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import threading
import os
import pickle
import torch
import cv2
import mysql.connector
from facenet_pytorch import InceptionResnetV1
import numpy as np


class AddCriminal:
    def __init__(self, root):
        self.root = root
        self.root.state('zoomed')
        self.root.title("Criminal Registration")

        # Paths for data
        self.embeddings_file = "Code/embeddings.pkl"
        self.ref_file = "Code/ref_name.pkl"

        # Load existing data
        self.ref_dict = self.load_pickle(self.ref_file)
        self.embeddings_dict = self.load_pickle(self.embeddings_file)

        # Limits for photo uploads
        self.min_photos = 5
        self.max_photos = 10
        self.photo_paths = []
        self.photo_labels = []

        # Facenet model
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = InceptionResnetV1(
            pretrained='vggface2').eval().to(self.device)

        # Main frame
        self.frame = Frame(self.root, bg="#F8FAFC")
        self.frame.pack(fill=BOTH, expand=1)

        Label(self.frame, text="Loading...", font=("Helvetica", 26, "bold"),
              bg="#F8FAFC", fg="gray").pack(expand=True)
        self.root.after(500, self.load_ui)

    # ----------------- Pickle utilities -----------------
    def load_pickle(self, file):
        if os.path.exists(file):
            with open(file, "rb") as f:
                return pickle.load(f)
        return {}

    def save_pickle(self, file, data):
        with open(file, "wb") as f:
            pickle.dump(data, f)

    # ----------------- UI -----------------
    def load_ui(self):
        for widget in self.frame.winfo_children():
            widget.destroy()

        self.crime_types = [
            "Select", "Assault", "Arson", "Murder", "Robbery", "Theft",
            "Fraud", "Drug Trafficking", "Cybercrime", "Terrorism", "Others"
        ]

        self.left_section()
        self.right_section()
        self.back_button()

    # ----------------- Back button -----------------
    def back_button(self):
        try:
            icon = Image.open("Images/back.png").resize((70, 70))
            self.icon = ImageTk.PhotoImage(icon)
            Button(self.frame, image=self.icon, border=0, bg="#F8FAFC",
                   cursor="hand2", command=self.go_back).place(x=10, y=10)
        except:
            pass

    def go_back(self):
        self.frame.destroy()
        from main_display import Main_Screen
        Main_Screen(self.root)

    # ----------------- Left section (photo upload) -----------------
    def left_section(self):
        self.photo_frame = Frame(
            self.frame, bg="#f9fafc", width=700, height=600, bd=1, relief=SOLID)
        self.photo_frame.place(x=100, y=80)
        self.photo_frame.pack_propagate(False)

        self.count = Label(
            self.photo_frame, text=f"Upload at least {self.min_photos} images", bg="#f9fafc", font="Helvetica 18 bold")
        self.count.place(relx=0.5, y=20, anchor="n")

        placeholder_img = Image.open("Images/camera.png").resize((200, 200))
        self.camera_image = ImageTk.PhotoImage(placeholder_img)
        self.photo_label = Label(
            self.photo_frame, image=self.camera_image, bg="#F8FAFC")
        self.photo_label.place(relx=0.5, rely=0.5, anchor="center")

        Button(self.frame, text="Upload", font=("Helvetica", 18, "bold"), width=10,
               bg="#e6f0ff", fg="black", cursor="hand2", relief=FLAT,
               command=self.upload_photos).place(x=230, y=700)
        Button(self.frame, text="Remove", font=("Helvetica", 18, "bold"), width=10,
               bg="#ffe6e6", fg="black", cursor="hand2", relief=FLAT,
               command=self.remove_photos).place(x=480, y=700)

    def upload_photos(self):
        file_paths = filedialog.askopenfilenames(
            filetypes=[("Image Files", "*.jpg;*.jpeg;*.png")])
        if not file_paths:
            return

        for path in file_paths:
            if len(self.photo_paths) >= self.max_photos:
                messagebox.showinfo(
                    "Info", f"Maximum {self.max_photos} photos allowed.")
                break

            self.photo_paths.append(path)

            if hasattr(self, "photo_label") and self.photo_label:
                self.photo_label.destroy()
                self.photo_label = None

            # Thumbnail display
            thumb_size = 150
            images_per_row = 3
            spacing_x = (self.photo_frame.winfo_width() -
                         images_per_row * thumb_size) // (images_per_row + 1)
            spacing_y = 20
            index = len(self.photo_paths) - 1
            row = index // images_per_row
            col = index % images_per_row
            x = spacing_x + col * (thumb_size + spacing_x)
            y = 60 + row * (thumb_size + spacing_y)

            img_thumb = Image.open(path).resize((thumb_size, thumb_size))
            imgtk = ImageTk.PhotoImage(img_thumb)
            lbl = Label(self.photo_frame, image=imgtk,
                        bg="#F8FAFC", bd=1, relief=SOLID)
            lbl.image = imgtk
            lbl.place(x=x, y=y)
            self.photo_labels.append(lbl)

        remaining = max(self.min_photos - len(self.photo_paths), 0)
        self.count.config(
            text=f"Upload at least {self.min_photos} images (you can upload up to {self.max_photos})")

    def remove_photos(self):
        for lbl in self.photo_labels:
            lbl.destroy()
        self.photo_labels.clear()
        self.photo_paths.clear()
        placeholder_img = Image.open("Images/camera.png").resize((200, 200))
        self.camera_image = ImageTk.PhotoImage(placeholder_img)
        self.photo_label = Label(
            self.photo_frame, image=self.camera_image, bg="#F8FAFC")
        self.photo_label.place(relx=0.5, rely=0.5, anchor="center")
        self.count.config(
            text=f"Upload at least {self.min_photos} images (you can upload up to {self.max_photos})")

    # ----------------- Right section (criminal info) -----------------
    def right_section(self):
        Label(self.frame, text="Add Criminal", bg="#F8FAFC",
              font=("Helvetica", 40, "bold")).place(x=900, y=70)
        Frame(self.frame, height=4, width=330, bg="blue").place(x=900, y=130)

        Label(self.frame, text="Enter Name", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=160)
        self.name_entry = Entry(self.frame, width=30, font=("Helvetica", 16),
                                relief=SOLID, bd=1)
        self.name_entry.place(x=900, y=190, height=35)

        Label(self.frame, text="Birth Date", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=240)
        self.date_entry = DateEntry(self.frame, width=12, font=("Helvetica", 16),
                                    background="white", foreground="black",
                                    borderwidth=2, date_pattern="dd/mm/y")
        self.date_entry.place(x=900, y=270, height=35)

        Label(self.frame, text="Gender", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=1150, y=240)
        self.gender_combo = ttk.Combobox(
            self.frame, width=12, font=("Helvetica", 16))
        self.gender_combo['values'] = ("Select", "Male", "Female", "Other")
        self.gender_combo.current(0)
        self.gender_combo.place(x=1150, y=270, height=35)

        Label(self.frame, text="Height (cm)", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=320)
        self.height_spinbox = Spinbox(self.frame, from_=50, to=250, width=10,
                                      font=("Helvetica", 16), relief=SOLID, bd=1)
        self.height_spinbox.place(x=900, y=350, height=35)

        Label(self.frame, text="Weight (kg)", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=1150, y=320)
        self.weight_spinbox = Spinbox(self.frame, from_=30, to=150, width=10,
                                      font=("Helvetica", 16), relief=SOLID, bd=1)
        self.weight_spinbox.place(x=1150, y=350, height=35)

        Label(self.frame, text="Special Marks", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=400)
        self.marks_entry = Entry(self.frame, width=40, font=("Helvetica", 16),
                                 relief=SOLID, bd=1)
        self.marks_entry.place(x=900, y=430, height=35)

        Label(self.frame, text="Type of Crime", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=480)
        self.crime_combo = ttk.Combobox(
            self.frame, width=39, font=("Helvetica", 16))
        self.crime_combo['values'] = self.crime_types
        self.crime_combo.current(0)
        self.crime_combo.place(x=900, y=510, height=35)

        Label(self.frame, text="Description", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=560)
        self.description_text = Text(self.frame, bg="#F8FAFC", width=40,
                                     height=2, borderwidth=1, relief=SOLID, font=("Helvetica", 16))
        self.description_text.place(x=900, y=590)

        Label(self.frame, text="Status", bg="#F8FAFC",
              font=("Helvetica", 16)).place(x=900, y=660)
        self.status_combo = ttk.Combobox(
            self.frame, width=20, font=("Helvetica", 16))
        self.status_combo['values'] = (
            "Select", "Active", "Inactive", "Released", "Pending")
        self.status_combo.current(0)
        self.status_combo.place(x=900, y=690, height=35)

        self.submit_button = Button(self.frame, text="✔ Submit", bg="#4a90e2", fg="white",
                                    font=("Helvetica", 18, "bold"), cursor="hand2", relief=FLAT,
                                    activebackground="#357ABD", command=self.start_submission)
        self.submit_button.place(x=1200, y=680, width=150, height=45)

    # ----------------- Submission -----------------
    def start_submission(self):
        self.submit_button.config(state=DISABLED)
        self.loading_label = Label(self.frame, text="Processing... Please wait ⏳", font=(
            "Helvetica", 18, "bold"), bg="#F8FAFC", fg="gray")
        self.loading_label.place(x=900, y=740)
        self.root.update_idletasks()
        threading.Thread(target=self.process_submission, daemon=True).start()

    def process_submission(self):
        try:
            name = self.name_entry.get().strip()
            if not name:
                self.show_warning("Name cannot be empty.")
                return
            if len(self.photo_paths) < self.min_photos:
                self.show_warning(
                    f"Please upload at least {self.min_photos} photos ({len(self.photo_paths)}/{self.min_photos} uploaded).")
                return

            # Assign ID
            existing_ids = set(self.ref_dict.keys())
            ref_id = max(existing_ids, default=0) + 1
            self.ref_dict[ref_id] = name
            self.save_pickle(self.ref_file, self.ref_dict)

            # ---------------- Embedding computation ----------------
            self.embeddings_dict[ref_id] = []
            for img_path in self.photo_paths:
                img = cv2.imread(img_path)
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                img_resized = cv2.resize(img_rgb, (160, 160))
                img_tensor = torch.tensor(
                    img_resized / 255., dtype=torch.float32).permute(2, 0, 1).unsqueeze(0).to(self.device)
                img_tensor = (img_tensor - 0.5) / 0.5
                with torch.no_grad():
                    embedding = self.model(img_tensor)
                self.embeddings_dict[ref_id].append(
                    embedding.cpu().numpy().flatten())
            self.save_pickle(self.embeddings_file, self.embeddings_dict)

            # ---------------- Save info to MySQL ----------------
            birth_date = self.date_entry.get_date()
            gender = self.gender_combo.get()
            height = int(self.height_spinbox.get())
            weight = int(self.weight_spinbox.get())
            special_marks = self.marks_entry.get().strip()
            crime_type = self.crime_combo.get()
            description = self.description_text.get("1.0", END).strip()
            status = self.status_combo.get()

            connection = mysql.connector.connect(
                host='localhost', user='root', password='Admin7017@', database='criminal_db')
            cursor = connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS criminals (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    Name VARCHAR(100),
                    Birth_date DATE,
                    Gender VARCHAR(10),
                    Height_cm INT,
                    Weight_kg INT,
                    Special_marks VARCHAR(255),
                    Crime_type VARCHAR(100),
                    Description TEXT,
                    Status VARCHAR(50),
                    ref_id INT
                )
            """)
            sql = """INSERT INTO criminals
                     (Name, Birth_date, Gender, Height_cm, Weight_kg, Special_marks,
                      Crime_type, Description, Status, ref_id)
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (name, birth_date, gender, height, weight,
                                 special_marks, crime_type, description, status, ref_id))
            connection.commit()
            self.show_info(f"Criminal '{name}' details saved successfully!")

        except Exception as e:
            self.show_error(f"Error: {e}")
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals() and connection.is_connected():
                connection.close()
            self.finish_submission()

    # ----------------- GUI messages -----------------
    def show_info(self, msg): self.root.after(
        0, lambda: messagebox.showinfo("Success", msg))

    def show_warning(self, msg): self.root.after(
        0, lambda: messagebox.showwarning("Warning", msg))

    def show_error(self, msg): self.root.after(
        0, lambda: messagebox.showerror("Error", msg))

    def finish_submission(self):
        def _finish():
            if hasattr(self, 'loading_label'):
                self.loading_label.destroy()
            self.submit_button.config(state=NORMAL)
        self.root.after(0, _finish)


# ----------------- Main -----------------
if __name__ == "__main__":
    root = Tk()
    app = AddCriminal(root)
    root.mainloop()
