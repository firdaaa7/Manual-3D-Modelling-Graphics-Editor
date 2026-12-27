import tkinter as tk
from ui.ui_controller import EditorUIController


def main():
    root = tk.Tk()
    EditorUIController(root)
    root.mainloop()


if __name__ == "__main__":
    main()
