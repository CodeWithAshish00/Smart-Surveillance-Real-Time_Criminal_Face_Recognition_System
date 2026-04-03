from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
import mysql.connector


class Login:
    def __init__(self, root):
        self.root = root
        # self.root.state("zoomed")
        self.width = self.root.winfo_screenwidth()
        self.height = self.root.winfo_screenheight()
        
        self.root.geometry(f'{self.width}x{self.height}')

        self.root.config(bg="white")
        self.root.title("Criminal Detection")
        self.root.minsize(500, 720)

        self.frame1 = Frame(self.root, bg="white")
        self.frame1.pack(fill=BOTH, expand=1)

        title = "AI-Powered Real-Time Criminal Identification System"
        Label(self.frame1,
              text=title,
              font=("Trebuchet MS", 40, "bold"),
              bg="white").place(x=120, y=20)

        self.set_image()
        self.ask_credentials()
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def set_image(self):
        local = Image.open("Images\image1.png")
        local = local.resize((800, 680), Image.LANCZOS)
        self.image = ImageTk.PhotoImage(local)
        label = Label(self.frame1, image=self.image, border=0)
        label.place(x=30, y=100)

    def signin(self):
        name = self.user.get().strip()
        password = self.code.get().strip()

        if not name or not password:
            messagebox.showerror(
                "Error", "Please enter both username and password")
            return

        try:
            # Connect to database
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="Admin7017@",
                database="criminal_db"
            )
            cursor = conn.cursor()

            query = "SELECT Name, Password FROM user_info WHERE Name=%s AND Password=%s"
            cursor.execute(query, (name, password))
            result = cursor.fetchone()

            if result:
                messagebox.showinfo(
                    "Success", "Login Successful\nYou can Proceed Further")
                self.root.unbind("<Return>")
                self.frame1.destroy()
                from main_display import Main_Screen
                Main_Screen(self.root, name)
            else:
                messagebox.showerror(
                    "Login Failed", "Invalid User ID or Password")

        except mysql.connector.Error as e:
            messagebox.showerror('Database Error', f'Error: {e}')

        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
                
    def on_enter(self, e):
        e.widget.delete(0, "end")

    def on_leave(self, e, text):
        name = e.widget.get() 
        if name == "":
            e.widget.insert(0, text)

    def ask_credentials(self):
        heading = Label(self.frame1, text="Sign In", fg="#57a1f8", bg="white")
        heading.config(font=("Microsoft YaHei UI Light", 50, "bold")) 
        heading.place(x=1000, y=150)
        Frame(self.frame1, width=45, height=4,
              bg="#57a1f8").place(x=1010, y=230)

        self.user = Entry(self.frame1, width=25, fg="black", border=0,
                          bg="white", font=("Microsoft YaHei UI Light", 30))
        self.user.place(x=850, y=300)  
        self.user.insert(0, "Username")
        self.user.bind("<FocusIn>", self.on_enter)  
        self.user.bind("<FocusOut>", lambda e: self.on_leave(e, "Username"))
        Frame(self.frame1, width=495, height=2, bg="black").place(x=850, y=357)
        
        
        self.code = Entry(self.frame1, width=25, fg="black", border=0,
                          bg="white", font=("Microsoft YaHei UI Light", 30))
        self.code.place(x=850, y=400)
        self.code.insert(0, "Password")
        self.code.bind("<FocusIn>", self.on_enter)
        self.code.bind("<FocusOut>", lambda e: self.on_leave(e, "Password"))
        Frame(self.frame1, width=495, height=2, bg="black").place(x=850, y=457)

        btn = Button(self.frame1, width=20, pady=7, text="Sign In", command=self.signin,
                     font=("Microsoft YaHei UI Light", 20, "bold"),
                     bg="#57a1f8", fg="white", border=0, cursor="hand2")
        btn.place(x=950, y=530)
        self.root.bind("<Return>", lambda e: self.signin())

        label = Label(self.frame1, text="Don't have an Account?", fg="black",
                      bg="white", font=("Microsoft YaHei UI Light", 18))
        label.place(x=930, y=630)

        sign_up = Button(self.frame1, width=6, text="Sign Up", cursor="hand2",
                         fg="#1E90FF", bg="white", border=0,
                         font=("Microsoft YaHei UI Light", 18, "bold"),
                         activebackground='white', command=self.signup)
        sign_up.place(x=1200, y=623)

    def signup(self):
        self.root.unbind("<Return>")
        self.frame1.destroy()
        from signup import SignUp
        SignUp(self.root)


if __name__ == "__main__":
    root = Tk()
    ob = Login(root)
    root.mainloop()
