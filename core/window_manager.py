from PIL import Image, ImageTk


class WindowManager:
    """
    Jembatan Library 2D minimal:
    Hanya mengonversi framebuffer piksel RGB mentah hasil rasterisasi manual
    menjadi PhotoImage untuk ditampilkan di jendela Tkinter.
    """

    @staticmethod
    def framebuffer_to_photoimage(width, height, rgb_bytearray):
        img = Image.frombytes("RGB", (width, height), bytes(rgb_bytearray))
        return ImageTk.PhotoImage(img)
