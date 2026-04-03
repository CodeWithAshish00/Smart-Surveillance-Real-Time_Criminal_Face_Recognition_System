from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import mysql.connector


class SignUp:
    def __init__(self, root):
        self.root = root
        self.root.state('zoomed')
        self.width = self.root.winfo_screenwidth
        self.frame = Frame(root, bg="#ebf8f9")
        self.frame.pack(fill=BOTH, expand=1)

        self.main_page()
        self.get_left_image()
        self.get_right_image()
        self.back_button()
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def go_back(self):
        self.frame.destroy()
        from login import Login
        Login(self.root)

    def back_button(self):
        icon = Image.open("Images/back.png")
        icon = icon.resize((70, 70), Image.LANCZOS)
        self.icon = ImageTk.PhotoImage(icon)

        btn = Button(self.frame,
                     image=self.icon,
                     border=0,
                     borderwidth=0,
                     bg="#ebf8f9",
                     cursor="hand2",
                     activebackground="#ebf8f9",
                     command=self.go_back)
        btn.place(x=10, y=10)

    def get_left_image(self):
        photo = Image.open("Images\left_image.png")
        photo = photo.resize((450, 770), Image.LANCZOS)
        self.left_image = ImageTk.PhotoImage(photo)
        Label(self.frame, image=self.left_image, border=0).place(x=30, y=10)

    def get_right_image(self):
        photo = Image.open("Images/right_image.png")
        photo = photo.resize((450, 770), Image.LANCZOS)
        self.right_image = ImageTk.PhotoImage(photo)
        Label(self.frame, image=self.right_image, border=0).place(x=1000, y=0)

    def on_enter(self, e, placeholder):
        if e.widget.get() == placeholder:
            e.widget.delete(0, "end")

    def on_leave(self, e, placeholder):
        if e.widget.get().strip() == "":
            e.widget.insert(0, placeholder)

    def check(self):
        name = self.name.get()
        designation = self.designation.get()
        badge_number = self.badge_number.get()
        phone = self.phno.get()
        new_password = self.new_password.get()
        confirm_password = self.confirm_password.get()

        # Validate fields
        if not name or name == "Enter Name" or \
           not designation or designation == "Enter Designation/Rank/Position" or \
           not badge_number or badge_number == "Enter Employee ID/Badge Number" or \
           not phone or phone == "Enter Mobile Number":
            messagebox.showerror("Error", "Please fill all required fields")
            return

        if not phone.isdigit() or len(phone) < 10:
            messagebox.showerror("Error", "Invalid Mobile Number")
            return

        if new_password != confirm_password or new_password.strip() == "":
            messagebox.showerror("Error", "Passwords do not match")
            return

        if self.save_in_database(name, designation, badge_number, phone, new_password):
            messagebox.showinfo("Success", f"{name} registered successfully!")
            self.frame.destroy()
            from login import Login
            Login(self.root)
        else:
            messagebox.showerror(
                "Error", "Failed to save user. Check database connection.")

    def main_page(self):
        # Title
        Label(self.frame, text="Registration", fg="#000", bg="#ebf8f9",
              font=("Microsoft YaHei UI Light", 50, "bold")).place(x=560, y=23)
        Frame(self.frame, width=80, height=3, bg='black').place(x=560, y=100)
        Frame(self.frame, width=255, height=3, bg='black').place(x=685, y=100)

        # Name Entry
        self.name = Entry(self.frame, width=28, fg="black", border=0,
                          bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.name.place(x=550, y=170)
        self.name.insert(0, "Enter Name")
        self.name.bind("<FocusIn>", lambda e: self.on_enter(e, "Enter Name"))
        self.name.bind("<FocusOut>", lambda e: self.on_leave(e, "Enter Name"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=210)

        # Designation/Rank/Position Entry
        self.designation = Entry(self.frame, width=28, fg="black",
                                 border=0, bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.designation.place(x=550, y=260)
        self.designation.insert(0, "Enter Designation/Rank/Position")
        self.designation.bind(
            "<FocusIn>", lambda e: self.on_enter(e, "Enter Designation/Rank/Position"))
        self.designation.bind(
            "<FocusOut>", lambda e: self.on_leave(e, "Enter Designation/Rank/Position"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=300)

        # Employee ID / Official ID / Badge Number Entry
        self.badge_number = Entry(self.frame, width=28, fg="black",
                                  border=0, bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.badge_number.place(x=550, y=350)
        self.badge_number.insert(
            0, "Enter ID/Badge Number")
        self.badge_number.bind(
            "<FocusIn>", lambda e: self.on_enter(e, "Enter ID/Badge Number"))
        self.badge_number.bind(
            "<FocusOut>", lambda e: self.on_leave(e, "Enter ID/Badge Number"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=390)

        self.phno = Entry(self.frame, width=28, fg="black", border=0,
                          bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.phno.place(x=550, y=440)
        self.phno.insert(0, "Enter Mobile Number")
        self.phno.bind("<FocusIn>", lambda e: self.on_enter(
            e, "Enter Mobile Number"))
        self.phno.bind("<FocusOut>", lambda e: self.on_leave(
            e, "Enter Mobile Number"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=480)

        # New Password Entry
        self.new_password = Entry(self.frame, width=28, fg="black", border=0,
                                  bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.new_password.place(x=550, y=530)
        self.new_password.insert(0, "Enter New Password")
        self.new_password.bind(
            "<FocusIn>", lambda e: self.on_enter(e, "Enter New Password"))
        self.new_password.bind(
            "<FocusOut>", lambda e: self.on_leave(e, "Enter New Password"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=570)

        # Confirm Password Entry
        self.confirm_password = Entry(self.frame, width=28, fg="black",
                                      border=0, bg="#ebf8f9", font=("Microsoft YaHei UI Light", 18))
        self.confirm_password.place(x=550, y=620)
        self.confirm_password.insert(0, "Enter Confirm Password")
        self.confirm_password.bind(
            "<FocusIn>", lambda e: self.on_enter(e, "Enter Confirm Password"))
        self.confirm_password.bind(
            "<FocusOut>", lambda e: self.on_leave(e, "Enter Confirm Password"))
        Frame(self.frame, width=400, height=2, bg="black").place(x=550, y=660)

        # Register Button
        Button(
            self.frame,
            text="Register",
            justify=CENTER,
            font=("Microsoft YaHei UI Light", 25, "bold"),
            bg="#57a1f8",
            fg="#222222",
            border=0,
            width=15,
            cursor="hand2",
            command=self.check
        ).place(x=600, y=700)

    def save_in_database(self, name, designation, badge_number, phone, password):
        try:
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="Admin7017@",
                database="criminal_db"
            )
            cursor = conn.cursor()
            # Create table if not exists
            cursor.execute('''CREATE TABLE IF NOT EXISTS user_info(
                                ID INT PRIMARY KEY AUTO_INCREMENT,
                                Name VARCHAR(50) NOT NULL,
                                Designation VARCHAR(50) NOT NULL,
                                Badge_Number VARCHAR(50),
                                Mobile_Number VARCHAR(15) UNIQUE,
                                Password VARCHAR(100),
                                Registered_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                              )''')

            # Insert user
            sql = '''INSERT INTO user_info (Name, Designation, Badge_Number, Mobile_Number, Password)
                     VALUES (%s, %s, %s, %s, %s)'''
            cursor.execute(
                sql, (name, designation, badge_number, phone, password))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except mysql.connector.Error as e:
            print("Database error:", e)
            return False


if __name__ == "__main__":
    root = Tk()
    ob = SignUp(root)
    root.mainloop()
