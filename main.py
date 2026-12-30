
import tkinter as tk
from tkinter import messagebox
import traceback

from login.login_window import LoginWindow


def main():
    root = tk.Tk()

    try:
        root.title("SmartBank - Admin Login")
        root.geometry("450x560+200+100")
        root.resizable(False, False)
        root.configure(bg="#101B2D")

        app = LoginWindow(root)

        # Force window to appear in front
        root.deiconify()
        root.lift()
        root.attributes("-topmost", True)
        root.focus_force()

        # Remove topmost after one second
        root.after(
            1000,
            lambda: root.attributes("-topmost", False)
        )

        print("SmartBank Login Window is running.")

        root.mainloop()

    except Exception:
        error = traceback.format_exc()
        print(error)

        try:
            messagebox.showerror(
                "SmartBank Startup Error",
                error,
                parent=root
            )
        except tk.TclError:
            pass

        root.destroy()


if __name__ == "__main__":
    main()
