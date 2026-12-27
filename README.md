# Manual 3D Modeling & Graphics Editor

Aplikasi **3D Graphics Editor** berbasis Python 3 murni yang membangun seluruh *3D rendering pipeline* secara manual di CPU tanpa pustaka grafika 3D (tanpa OpenGL/PyOpenGL/GPU). Pustaka 2D (**Tkinter** + **Pillow `Image.frombytes`**) hanya digunakan untuk menampilkan *framebuffer* piksel RGB mentah ke layar.

## Fitur Utama
- **Software Rasterizer & Manual Z-Buffer (HSR):** Traversal *triangle bounding box*, *pixel-center sampling*, fungsi tepi (*edge function*), koordinat *barycentric*, interpolasi kedalaman Z, dan pengujian visibilitas per piksel.
- **Mode Rendering:** `Wireframe`, `Hidden-Line`, `Flat Shading`, dan `Smooth Shading` (Phong per piksel) dengan tekstur UV prosedural (`checker`, `brick`, `glass`).
- **Transformasi & Pipeline 3D:** Matriks 4x4 (*Translate, Rotate, Scale, Shear, Reflection*) beserta *Undo/Redo*, proyeksi *Perspective* & *Orthographic*, *3D Frustum Clipping*, dan *Multiple Windowing (4-View)*.
- **Primitif & Galeri Bangunan NIM:** Primitif 3D (`Block`, `Sphere`, `Cylinder`, `Cone`, `Torus`, `Wedge`, `POINTS`, `LINES`) serta 5 model bangunan 3D NIM (`015`, `002`, `025`, `035`, `008`).
- **Menu Pengujian Artikel:** Sakelar *Z-Buffer* (`ON/OFF`), uji tepi ketat (`w > 0.0` vs `w >= -1e-4`), skenario uji tumpang-tindih/perpotongan objek, dan pencatat waktu *render* (`ms`).

## Struktur Proyek
```text
3d_graphics_editor/
├── main.py
├── requirements.txt
├── core/          # Window manager, viewport manager, & sistem koordinat
├── math3d/        # Vektor, matriks 4x4, & riwayat transformasi
├── geometry/      # Generator primitif 3D, mesh, & B-rep
├── pipeline/      # Kamera, proyeksi, & 3D clipping
├── rendering/     # Software rasterizer, manual Z-Buffer, HSR, & Phong shading
├── scene/         # Scene manager & object picking
├── buildings/     # Generator 5 bangunan 3D NIM
└── ui/            # Antarmuka Tkinter & menu pengujian