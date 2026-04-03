from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import time


class Main_Screen:
    def __init__(self, root, username="User"):
        self.root = root
        self.username = username
        self.frame = Frame(self.root, bg="white")
        self.frame.pack(fill=BOTH, expand=1)

        self.root.title("Criminal Detection")
        self.root.state("zoomed")

        self.back_button()
        self.get_image()
        self.display()

    def go_back(self):
        self.frame.destroy()
        # avoids the circular import below
        from login import Login
        Login(self.root)

    def back_button(self):
        icon = Image.open("Images/back.png")
        icon = icon.resize((70, 70), Image.LANCZOS)
        self.icon = ImageTk.PhotoImage(icon)

        btn = Button(self.frame,
                     image=self.icon,
                     border=0,
                     bg="white",
                     cursor="hand2",
                     activebackground="white",
                     command=self.go_back)
        btn.place(x=10, y=10)

    def get_image(self):
        img = Image.open("Images/main.png")
        img = img.resize((980, 800), Image.LANCZOS)
        self.photo = ImageTk.PhotoImage(img)
        Label(self.frame, image=self.photo,
              borderwidth=0).place(x=550, y=10)

    def get_greeting(self):
        hour = time.localtime().tm_hour
        if hour < 12:
            return f"Good Morning,\n{self.username}"
        elif hour < 18:
            return f"Good Afternoon,\n{self.username}"
        else:
            return f"Good Evening,\n{self.username}"

    def display(self):
        label = Label(self.frame, text=self.get_greeting())
        label.config(font=("Trebuchet MS", 50),
                     bg="white", border=0)
        label.place(x=90, y=120)

        btn1 = Button(self.frame, text="Add to criminal registry",
                      width=22, height=2,
                      font="verdana 20",
                      borderwidth=1, relief=SOLID,
                      bg="white", activebackground="white",
                      cursor="hand2",
                      command=self.add_criminal)
        btn1.place(x=120, y=345)

        btn2 = Button(self.frame, text="AI-Powered Surveillance",
                      width=22, height=2,
                      font="verdana 20",
                      borderwidth=1, relief=SOLID,
                      bg="white", activebackground="white",
                      cursor="hand2",
                      command=self.surveillance)
        btn2.place(x=120, y=470)

        for b in (btn1, btn2):
            b.bind("<Enter>", lambda e: e.widget.config(bg="#e6e6e6"))
            b.bind("<Leave>", lambda e: e.widget.config(bg="white"))

    def add_criminal(self):
        messagebox.showinfo("Action", "Add criminal registry clicked!")
        self.frame.destroy()
        from criminal_registration import AddCriminal
        AddCriminal(self.root)

    def surveillance(self):
        messagebox.showinfo("Action", "AI-Powered Surveillance clicked!")
        self.frame.destroy()
        from surveillance import Surveillance
        Surveillance(self.root)


if __name__ == "__main__":
    root = Tk()
    ob = Main_Screen(root)
    root.mainloop()
