import tkinter as tk


sc_w = 3456//2
sc_h = 2234//2


class Interface:
    def __init__(self, name="tk"):

        self.root = tk.Toplevel()
        self.root.title(name)
        self.root.geometry(f'{sc_w}x{sc_h}')
        self.root.overrideredirect(True)  # remove top bar and boarder
        self.root.update_idletasks()
        self.root.lift()

        # self.root.wm_attributes("-topmost", True)  # keep on top
        self.root.wm_attributes("-transparent", True)  # make it able to be transparent
        self.root.config(bg='systemTransparent')  # make the root itself transparent

        self.canvas = tk.Canvas(self.root, width=sc_w, height=sc_h, bg="systemTransparent", highlightthickness=0)
        self.canvas.place(x=0, y=0)
        self.ids = []

    def line(self, pts, arg):
        self.ids.append(self.canvas.create_line(*pts, **arg))

    def reset(self):
        self.canvas.delete(tk.ALL)
        self.canvas.update()  # ← flush the clear immediately
        self.ids = []

    def update(self):
        self.root.update_idletasks()
        self.root.update()
