import os
import json
import tkinter as tk
from tkcalendar import DateEntry
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ----------------------- SIMPAN DATA --------------------------
DATA_FILE = "aktivitas_data.json"
# ----------------------- SIMPAN DATA END --------------------------

# ----------------------- DATA MODEL -----------------------
class Aktivitas(ABC): #Abstraction

    def __init__(self, nama, catatan=""):
        self._nama = nama #protect (encapsulation)
        self._catatan = catatan #protect (encapsulation)

    @abstractmethod
    def deskripsi(self): #abstraction
        pass

    @property
    def nama(self): #getter
        return self._nama

    @nama.setter
    def nama(self, value): #setter
        self._nama = value

    @property
    def catatan(self): #getter
        return self._catatan

    @catatan.setter
    def catatan(self, value): #setter
        self._catatan = value


class Tugas(Aktivitas): #inheritance

    def __init__(self, nama, deadline, mata_kuliah, dosen, catatan=""):
        super().__init__(nama, catatan) #dari parent class
        self.deadline = deadline
        self.mata_kuliah = mata_kuliah
        self.dosen = dosen

    def __repr__(self): #overriding
        return (f"Tugas(nama={self.nama}, "
                f"deadline={self.deadline}, "
                f"mata_kuliah={self.mata_kuliah}, "
                f"dosen={self.dosen}, "
                f"catatan={self.catatan})")

    def deskripsi(self): #overriding + polymorphism
        return (f"Tugas: {self.nama}\n"
                f"Deadline: {self.deadline}\n"
                f"Mata Kuliah: {self.mata_kuliah}\n"
                f"Dosen: {self.dosen}\n"
                f"Catatan: {self.catatan or 'Tidak Ada'}")


class Kebiasaan(Aktivitas): #inheritance

    def __init__(self, nama, waktu, hari, catatan=""): #dari parent class
        super().__init__(nama, catatan)
        self.waktu = waktu
        self.hari = hari

    def __repr__(self):  #overriding
        return (f"Kebiasaan(nama={self.nama}, "
                f"waktu={self.waktu}, "
                f"hari={self.hari}, "
                f"catatan={self.catatan})")
    
    def deskripsi(self):  #overriding + polymorphism
        return (f"Kebiasaan: {self.nama}\n"
                f"Waktu: {self.waktu}\n"
                f"Hari: {', '.join(self.hari)}\n"
                f"Catatan: {self.catatan or 'Tidak Ada'}")


class Mood(Aktivitas): #inheritance
    def __init__(self, nama, mood, waktu=None, catatan=""): #dari parent class
        super().__init__(nama, catatan)
        self.mood = mood
        self.waktu = waktu or datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    def __repr__(self): #overriding
        return (f"Mood(nama={self.nama}, "
                f"mood={self.mood}, "
                f"waktu={self.waktu}, "
                f"catatan={self.catatan})")

    def deskripsi(self): #overriding + polymorphism
        return (f"Mood Tracking: {self.nama}\n"
                f"Mood: {self.mood}\n"
                f"Waktu: {self.waktu}\n"
                f"Catatan: {self.catatan or 'Tidak Ada'}")
#  ----------------------- DATA MODEL END --------------------------

# ----------------------- GLOBAL VARIABLES -----------------------
aktivitas_list = []
user_activities = {}
logged_in_user = None
data_mood = []
#  ----------------------- GLOBAL VARIABLES END --------------------------

# ----------------------- Functions -----------------------
def sign_in():
    global logged_in_user

    nama_pengguna = entry_nama_pengguna_sign_in.get().strip()
    if not nama_pengguna:
        messagebox.showerror("Error", "Nama pengguna tidak boleh kosong!")
        return

    if nama_pengguna in user_activities:
        messagebox.showerror("Error", "Nama pengguna sudah terdaftar!")
        return

    user_activities[nama_pengguna] = []
    messagebox.showinfo("Sign In Sukses", f"Nama pengguna '{nama_pengguna}' berhasil didaftarkan!")
    entry_nama_pengguna_sign_in.delete(0, tk.END)  # Kosongkan entry setelah pendaftaran
    frame_sign_in.pack_forget()  # Sembunyikan frame sign in
    frame_login.pack()  # Tampilkan frame login

    simpan_data_ke_file()

def login():
    global logged_in_user, data_mood

    nama_pengguna = entry_nama_pengguna.get().strip() 
    if not nama_pengguna:
        messagebox.showerror("Error", "Nama pengguna tidak boleh kosong!")
        return

    if nama_pengguna not in user_activities:
        messagebox.showerror(
            "Error",
            "Nama pengguna tidak terdaftar! Belum Sign In yaaa :(")
        return

    logged_in_user = nama_pengguna  # Set pengguna yang login
    aktivitas_list.clear()
    aktivitas_list.extend(user_activities.get(nama_pengguna, []))
    user_activities.setdefault(nama_pengguna, [])

    # Reset data_mood untuk pengguna yang baru login
    data_mood = []
    
    # Tambahkan skor mood dari aktivitas mood yang ada
    nilai_mood = {
        "sedih": 10,
        "lelah": 30,
        "bahagia": 80,
        "bersemangat": 100
    }
    
    # Filter dan tambahkan mood untuk pengguna yang sedang login
    mood_aktivitas = [a for a in aktivitas_list if isinstance(a, Mood)]
    data_mood = [nilai_mood.get(a.mood, 0) for a in mood_aktivitas]

    print(f"Pengguna berhasil login: {logged_in_user}")  # Debugging
    messagebox.showinfo("Login Sukses", f"Selamat datang, {logged_in_user}!")
    enable_tabs()
    frame_login.pack_forget()
    notebook.pack(pady=10, expand=True)

    # Perbarui grafik mood setelah login
    perbarui_grafik()
    
    # Tampilkan rata-rata mood
    rata_rata = sum(data_mood) / len(data_mood) if data_mood else 0
    # lbl_rata_rata.config(text=f"Rata-rata Mood: {rata_rata:.2f}", font=("Helvetica", 12))
    lbl_kondisi_mood = tk.Label(frame_grafik)
    lbl_kondisi_mood.pack(pady=1)

def logout():
    global logged_in_user

    if logged_in_user:
        simpan_data_ke_file()
        print(f"Data untuk {logged_in_user} disimpan sebelum logout.")
    
    if messagebox.askyesno("Logout", "Apakah Kamu benar benar ingin logout? :("):
        user_activities[logged_in_user] = aktivitas_list.copy()
        simpan_data_ke_file()  # Simpan data saat logout
        logged_in_user = None
        aktivitas_list.clear()

        disable_tabs()
        notebook.pack_forget()
        frame_login.pack()
        messagebox.showinfo("Logout", "Anda telah logout.")

def exit_app():
    if messagebox.askyesno("Keluar",
                           "Apakah Anda yakin ingin meninggalkan aplikasi? :("):
        root.destroy()


def enable_tabs():
    for i in range(len(notebook.tabs())):
        notebook.tab(i, state="normal")


def disable_tabs():
    for i in range(len(notebook.tabs())):
        notebook.tab(i, state="disabled")


def tambah_tugas():
    nama = entry_nama_tugas.get()
    deadline = entry_deadline_tugas.get_date()
    mata_kuliah = entry_mata_kuliah.get()
    dosen = entry_dosen.get()
    catatan = text_catatan_tugas.get("1.0", tk.END).strip()

    if not (nama and deadline and mata_kuliah and dosen):
        messagebox.showerror("Error", "Semua field tugas harus diisi!")
        return

    deadline_str = deadline.strftime("%d-%m-%Y")

    tugas = Tugas(nama, deadline_str, mata_kuliah, dosen, catatan)
    aktivitas_list.append(tugas)
    simpan_data_ke_file()
    print(f"Berhasil menambahkan tugas: {tugas}")
    messagebox.showinfo("Sukses", f"Tugas '{nama}' berhasil ditambahkan!")
    clear_fields(entry_nama_tugas, entry_mata_kuliah, entry_dosen,
                 text_widgets=[text_catatan_tugas])
    entry_deadline_tugas.set_date(datetime.now())

def tambah_kebiasaan():
    nama = entry_nama_kebiasaan.get()
    waktu = f"{jam_var.get()}:{menit_var.get()}"
    hari = [day for day, var in hari_vars.items() if var.get()]
    catatan = text_catatan_kebiasaan.get("1.0", tk.END).strip()

    if not (nama and waktu and hari):
        messagebox.showerror("Error", "Semua field kebiasaan harus diisi!")
        return

    kebiasaan = Kebiasaan(nama, waktu, hari, catatan)
    aktivitas_list.append(kebiasaan)
    simpan_data_ke_file()
    print(f"Berhasil menambahkan aktivitas untuk {logged_in_user}")
    messagebox.showinfo("Sukses", f"Kebiasaan '{nama}' berhasil ditambahkan!")

    clear_fields(entry_nama_kebiasaan, text_widgets=[text_catatan_kebiasaan])
    jam_combobox.current(0)
    menit_combobox.current(0)

def motivasi_harian(mood):
    kutipan = {
        "bahagia": "Tetap Rendah Hati. Dihina tidak tumbang, Dipuji tidak terbang.",
        "sedih" : "Hidup itu bagaikan naik rollercoaster, kadang di atas kadang terjun bebas",
        "lelah": "Istirahat sejenak, beli mixue hari ini",
        "bersemangat": "Gunakan hari ini untuk kegiatan bermanfaat!"
    }
    return kutipan.get(mood, "Mood tidak dikenali, kamu gak papa?")


def clear_mood_fields():
    mood_var.set("")
    text_catatan_mood.delete("1.0", tk.END)


def tampilkan_aktivitas():
    if not aktivitas_list:
        messagebox.showinfo("Daftar Aktivitas",
                            "Belum ada aktivitas yang ditambahkan.")
        return

    aktivitas_str = "\n\n".join([a.deskripsi() for a in aktivitas_list])
    messagebox.showinfo(f"Daftar Aktivitas ({logged_in_user})", aktivitas_str)

def clear_fields(*entries, text_widgets=None):
    for entry in entries:
        entry.delete(0, tk.END)
    if text_widgets:
        for text_widget in text_widgets:
            text_widget.delete("1.0", tk.END)

def switch_to_sign_in():
    frame_login.pack_forget()  # Sembunyikan frame login
    frame_sign_in.pack()  # Tampilkan frame sign in

def switch_to_login():
    frame_sign_in.pack_forget()  # Sembunyikan frame sign in
    frame_login.pack()  # Tampilkan frame login

def tambah_mood():
    mood = mood_var.get()
    catatan = text_catatan_mood.get("1.0", tk.END).strip()
    if mood:
        # Nilai mood berdasarkan input
        nilai_mood = {"bahagia": 80, "sedih": 10, "lelah": 30, "bersemangat": 100}
        skor = nilai_mood.get(mood, 0)
        data_mood.append(skor)

        # Tambahkan mood ke aktivitas_list
        aktivitas_list.append(Mood(logged_in_user, mood, catatan=catatan))

        simpan_data_ke_file()
        print(f"Berhasil menambahkan aktivitas untuk {logged_in_user}")
        # messagebox.showinfo("Motivasi hari ini : \n", motivasi_harian(mood))
        
        #nampilin motivasi hehe
        tampilkan_motivasi(mood)

        # Perbarui grafik
        perbarui_grafik()

        # Tampilkan rata-rata mood
        rata_rata = sum(data_mood) / len(data_mood) if data_mood else 0
        # lbl_rata_rata.config(text=f"Rata-rata Mood: {rata_rata:.2f}", font=("Helvetica", 12, "bold"))
        lbl_kondisi_mood = tk.Label(frame_grafik, text="Kondisi Mood: ", font=("Helvetica", 12, "Bold"))
        lbl_kondisi_mood.pack(pady=1)

        # Bersihkan input
        mood_var.set("")
        text_catatan_mood.delete("1.0", tk.END)

def tampilkan_motivasi(mood):
    # Window baru untuk menampilkan motivasi
    motivasi_window = tk.Toplevel(root)
    motivasi_window.title("Motivasi Harian")
    motivasi_window.geometry("400x330")

    # Tampilkan teks motivasi
    motivasi = motivasi_harian(mood)
    tk.Label(motivasi_window, text=motivasi, font=("Helvetica", 12), wraplength=300).pack(pady=10)

    # Pilih gambar berdasarkan mood
    gambar_mood = {
        "bahagia": "images/bahagia.jpg",
        "sedih": "images/sedih.jpg",
        "lelah": "images/lelah.jpg",
        "bersemangat": "images/bersemangat.jpg"
    }
    gambar_path = gambar_mood.get(mood, "images/bersemangat.jpg")

    try:
        # Muat dan tampilkan gambar
        img = Image.open(gambar_path)
        img = img.resize((200, 200), Image.Resampling.LANCZOS)  # Gunakan metode baru untuk resampling
        img_tk = ImageTk.PhotoImage(img)
        img_label = tk.Label(motivasi_window, image=img_tk)
        img_label.image = img_tk  # Simpan referensi agar gambar tetap muncul
        img_label.pack(pady=10)
    except Exception as e:
        print(f"Kesalahan saat memuat gambar: {e}")
        tk.Label(motivasi_window, text="Gambar tidak dapat ditampilkan.", fg="red").pack()
    
    tk.Button(motivasi_window, text="Ok", command=motivasi_window.destroy).pack(pady=5)

def perbarui_grafik():
    # Perbarui isi grafik
    ax.clear()
    ax.plot(data_mood, marker='o', label='Mood Tracking', color='blue')
    ax.set_title("Grafik Mood")
    ax.set_ylabel("Skor Mood")
    ax.set_ylim(0, 100)
    ax.legend()
    canvas.draw()
    
        # Hitung rata-rata mood
    rata_rata = sum(data_mood) / len(data_mood) if data_mood else 0
    # lbl_rata_rata.config(text=f"Rata-rata Mood: {rata_rata:.2f}")

    # Tentukan kategori mood
    if rata_rata <= 40:
        kategori = "Jelek"
        pesan = "Waduh gawat ini, hikmal akan datang menghiburmu!!"
    elif 41 <= rata_rata <= 70:
        kategori = "Biasa"
        pesan = "Coba deh liat sekeliling, ada mixue ga? Beli aja gak papa :)"
    elif 81 <= rata_rata <= 95:
        kategori = "Bagus"
        pesan = "Keren! Tetap positif seperti hikmal yang sedang terbang!"
    else:  # 96–100
        kategori = "Super"
        pesan = "Mantep banget, kamu udah gaperlu dihibur hikmal lagi nih :)"

    # Tampilkan pesan berdasarkan kategori
    lbl_kondisi_mood.config(text=f"Mood kamu lagi ada di kondisi {kategori} nih!\n{pesan}", font=("Helvetica", 10, "bold"))

def simpan_data_ke_file():
    if not logged_in_user:
        print("Gagal menyimpan: Tidak ada pengguna yang login.")
        return

    try:
        # Konversi aktivitas_list menjadi dictionary
        user_data = {
            logged_in_user: [a.__dict__ for a in aktivitas_list]
        }
        # Muat data lama jika file sudah ada
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as file:
                try:
                    existing_data = json.load(file)
                except json.JSONDecodeError:
                    existing_data = {}
        else:
            existing_data = {}

        # Perbarui data lama dengan data baru
        existing_data.update(user_data)

        # Simpan data ke file
        with open(DATA_FILE, "w") as file:
            json.dump(existing_data, file, indent=4)
            print(f"Data berhasil disimpan untuk pengguna: {logged_in_user}")
    except Exception as e:
        print(f"Terjadi kesalahan saat menyimpan data: {e}")

def muat_data_dari_file():
    global user_activities

    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            # Konversi dictionary ke objek aktivitas
            for user, aktivitas_list_data in data.items():
                aktivitas_objs = []
                for aktivitas_data in aktivitas_list_data:
                    if "deadline" in aktivitas_data:  # Jika ini adalah Tugas
                        aktivitas_objs.append(
                            Tugas(
                                aktivitas_data["_nama"],
                                aktivitas_data["deadline"],
                                aktivitas_data["mata_kuliah"],
                                aktivitas_data["dosen"],
                                aktivitas_data.get("_catatan", "")
                            )
                        )
                    elif "hari" in aktivitas_data:  # Jika ini adalah Kebiasaan
                        aktivitas_objs.append(
                            Kebiasaan(
                                aktivitas_data["_nama"],
                                aktivitas_data["waktu"],
                                aktivitas_data["hari"],
                                aktivitas_data.get("_catatan", "")
                            )
                        )
                    elif "mood" in aktivitas_data:  # Jika ini adalah Mood
                        aktivitas_objs.append(
                            Mood(
                                aktivitas_data["_nama"],
                                aktivitas_data["mood"],
                                aktivitas_data["waktu"],
                                aktivitas_data.get("_catatan", "")
                            )
                        )

                user_activities[user] = aktivitas_objs
            print("Data berhasil dimuat dari file JSON.")
        except Exception as e:
            print(f"Terjadi kesalahan saat memuat data: {e}")
    else:
        print("File data tidak ditemukan. Memulai dengan data kosong.")
        user_activities = {}

def tampilkan_aktivitas_langsung(event):
    selected_tab = event.widget.tab(event.widget.index("current"), "text")
    if selected_tab == "Lihat Aktivitas":
        # Bersihkan frame sebelum menampilkan tabel baru
        for widget in frame_lihat_aktivitas.winfo_children():
            widget.destroy()
        
        # Tugas
        if tugas_list := [a for a in aktivitas_list if isinstance(a, Tugas)]:
            tk.Label(frame_lihat_aktivitas, text="Tugas", font=("Arial", 14, "bold")).pack(pady=(10, 5))
            tree_tugas = ttk.Treeview(frame_lihat_aktivitas, columns=("Nama", "Deadline", "Mata Kuliah", "Dosen"), show="headings")
            tree_tugas.heading("Nama", text="Nama")
            tree_tugas.heading("Deadline", text="Deadline")
            tree_tugas.heading("Mata Kuliah", text="Mata Kuliah")
            tree_tugas.heading("Dosen", text="Dosen")
            for tugas in tugas_list:
                tree_tugas.insert("", "end", values=(tugas.nama, tugas.deadline, tugas.mata_kuliah, tugas.dosen))
            tree_tugas.pack(pady=5, fill="x")

        # Kebiasaan
        if kebiasaan_list := [a for a in aktivitas_list if isinstance(a, Kebiasaan)]:
            tk.Label(frame_lihat_aktivitas, text="Kebiasaan", font=("Arial", 14, "bold")).pack(pady=(10, 5))
            tree_kebiasaan = ttk.Treeview(frame_lihat_aktivitas, columns=("Nama", "Waktu", "Hari"), show="headings")
            tree_kebiasaan.heading("Nama", text="Nama")
            tree_kebiasaan.heading("Waktu", text="Waktu")
            tree_kebiasaan.heading("Hari", text="Hari")
            for kebiasaan in kebiasaan_list:
                tree_kebiasaan.insert("", "end", values=(kebiasaan.nama, kebiasaan.waktu, ", ".join(kebiasaan.hari)))
            tree_kebiasaan.pack(pady=5, fill="x")

        # Mood
        if mood_list := [a for a in aktivitas_list if isinstance(a, Mood)]:
            tk.Label(frame_lihat_aktivitas, text="Mood", font=("Arial", 14, "bold")).pack(pady=(10, 5))
            tree_mood = ttk.Treeview(frame_lihat_aktivitas, columns=("Nama", "Mood", "Waktu"), show="headings")
            tree_mood.heading("Nama", text="Nama")
            tree_mood.heading("Mood", text="Mood")
            tree_mood.heading("Waktu", text="Waktu")
            for mood in mood_list:
                tree_mood.insert("", "end", values=(mood.nama, mood.mood, mood.waktu))
            tree_mood.pack(pady=5, fill="x")

#  ----------------------- FUNCTIONS END --------------------------

# ----------------------- GUI -----------------------
root = tk.Tk()
muat_data_dari_file()
root.title("Aplikasi Manajemen Aktivitas")
root.geometry("640x480")

# -- Frame Login --
frame_login = tk.Frame(root)
frame_login.pack()

tk.Label(frame_login, text="Login", font=("Arial", 16)).pack(pady=10)
tk.Label(frame_login, text="Nama Pengguna:").pack()
entry_nama_pengguna = tk.Entry(frame_login)
entry_nama_pengguna.pack(pady=5)

btn_login = tk.Button(frame_login, text="Login", command=login)
btn_login.pack(pady=5)

btn_exit = tk.Button(frame_login, text="Exit", command=exit_app)
btn_exit.pack(pady=5)

btn_sign_in = tk.Button(frame_login, text="Belum punya akun?", command=switch_to_sign_in)
btn_sign_in.pack(pady=5)
# -- Frame Login End --

# -- Frame Sign In --
frame_sign_in = tk.Frame(root)

tk.Label(frame_sign_in, text="Sign In", font=("Arial", 16)).pack(pady=10)
tk.Label(frame_sign_in, text="Nama Pengguna:").pack()
entry_nama_pengguna_sign_in = tk.Entry(frame_sign_in)
entry_nama_pengguna_sign_in.pack(pady=5)

btn_sign_in_confirm = tk.Button(frame_sign_in, text="Sign In", command=sign_in)
btn_sign_in_confirm.pack(pady=5)

btn_back_to_login = tk.Button(frame_sign_in, text="Kembali ke Login", command=switch_to_login)
btn_back_to_login.pack(pady=5)
# -- Frame Sign In End --

# Notebook
notebook = ttk.Notebook(root)

# Tab Tambah Tugas
frame_tugas = tk.Frame(notebook)
tk.Label(frame_tugas, text="Tambah Tugas").pack()
tk.Label(frame_tugas, text="Nama Tugas:").pack()
entry_nama_tugas = tk.Entry(frame_tugas)
entry_nama_tugas.pack()
tk.Label(frame_tugas, text="Deadline (Pilih Tanggal):").pack()
entry_deadline_tugas = DateEntry(frame_tugas,
                                 date_pattern="dd-mm-yyyy",
                                 width=12,
                                 background="darkblue",
                                 foreground="white",
                                 borderwidth=2,
                                 year=datetime.now().year,
                                 month=datetime.now().month,
                                 day=datetime.now().day)
entry_deadline_tugas.pack()
tk.Label(frame_tugas, text="Mata Kuliah:").pack()
entry_mata_kuliah = tk.Entry(frame_tugas)
entry_mata_kuliah.pack()
tk.Label(frame_tugas, text="Dosen:").pack()
entry_dosen = tk.Entry(frame_tugas)
entry_dosen.pack()
tk.Label(frame_tugas, text="Catatan:").pack()
text_catatan_tugas = tk.Text(frame_tugas, height=4)
text_catatan_tugas.pack()

tk.Button(frame_tugas, text="Tambah Tugas", command=tambah_tugas).pack(pady=5)
notebook.add(frame_tugas, text="Tambah Tugas")

# Tab Tambah Kebiasaan
frame_kebiasaan = tk.Frame(notebook)
tk.Label(frame_kebiasaan, text="Tambah Kebiasaan").pack()
tk.Label(frame_kebiasaan, text="Nama Kebiasaan:").pack()
entry_nama_kebiasaan = tk.Entry(frame_kebiasaan)
entry_nama_kebiasaan.pack()

tk.Label(frame_kebiasaan, text="Jam:").pack()
jam_var = tk.StringVar()
jam_combobox = ttk.Combobox(frame_kebiasaan,
                            textvariable=jam_var,
                            state="readonly")
jam_combobox['values'] = [f"{i:02d}" for i in range(24)]  # Jam 00-23
jam_combobox.current(0)  # Set default to 00
jam_combobox.pack()

tk.Label(frame_kebiasaan, text="Menit:").pack()
menit_var = tk.StringVar()
menit_combobox = ttk.Combobox(frame_kebiasaan,
                              textvariable=menit_var,
                              state="readonly")
menit_combobox['values'] = [f"{i:02d}" for i in range(60)]  # Menit 00-59
menit_combobox.current(0)  # Set default to 00
menit_combobox.pack()

tk.Label(frame_kebiasaan, text="Hari:").pack()

# Tab Tambah Kebiasaan
frame_kebiasaan = tk.Frame(notebook)
tk.Label(frame_kebiasaan, text="Tambah Kebiasaan").pack()
tk.Label(frame_kebiasaan, text="Nama Kebiasaan:").pack(pady=(10, 0))
entry_nama_kebiasaan = tk.Entry(frame_kebiasaan)
entry_nama_kebiasaan.pack(pady=(0, 10))  

# Frame untuk jam dan menit
waktu_frame = tk.Frame(frame_kebiasaan)
waktu_frame.pack(pady=(10, 0))  # Menambahkan jarak di atas

tk.Label(waktu_frame, text="Jam:").pack(side="left")
jam_var = tk.StringVar()
jam_combobox = ttk.Combobox(waktu_frame,
                            textvariable=jam_var,
                            state="readonly")
jam_combobox['values'] = [f"{i:02d}" for i in range(24)]  # Jam 00-23
jam_combobox.current(0)  # Set default to 00
jam_combobox.pack(side="left", padx=5)

tk.Label(waktu_frame, text="Menit:").pack(side="left")
menit_var = tk.StringVar()
menit_combobox = ttk.Combobox(waktu_frame,
                              textvariable=menit_var,
                              state="readonly")
menit_combobox['values'] = [f"{i:02d}" for i in range(60)]  # Menit 00-59
menit_combobox.current(0)  # Set default to 00
menit_combobox.pack(side="left", padx=5)

tk.Label(frame_kebiasaan, text="Hari:").pack(pady=(10, 0)) 

# Frame untuk checkbox hari
hari_frame = tk.Frame(frame_kebiasaan)
hari_frame.pack()

hari_vars = {
    day: tk.BooleanVar()
    for day in
    ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
}

for day, var in hari_vars.items():
    tk.Checkbutton(hari_frame, text=day, variable=var).pack(side="left", padx=5)

tk.Label(frame_kebiasaan, text="Catatan:").pack(pady=(10, 0)) 
text_catatan_kebiasaan = tk.Text(frame_kebiasaan, height=4)
text_catatan_kebiasaan.pack(pady=(0, 10)) 

tk.Button(frame_kebiasaan, text="Tambah Kebiasaan",
          command=tambah_kebiasaan).pack(pady=5)
notebook.add(frame_kebiasaan, text="Tambah Kebiasaan")

# Tab tambah mood
frame_mood = tk.Frame(notebook)
tk.Label(frame_mood, text="Tambah Mood Tracking").pack()

mood_var = tk.StringVar()
tk.Label(frame_mood, text="Mood:").pack()
tk.OptionMenu(frame_mood, mood_var, "bahagia", "sedih", "lelah", "bersemangat").pack()

tk.Label(frame_mood, text="Catatan:").pack()
text_catatan_mood = tk.Text(frame_mood, height=4)
text_catatan_mood.pack()

btn_tambah_mood = tk.Button(frame_mood, text="Tambah Mood Tracking", command=tambah_mood)
btn_tambah_mood.pack()

notebook.add(frame_mood, text="Tambah Mood")

# Frame untuk grafik
frame_grafik = tk.Frame(notebook)
frame_grafik.pack(fill="both", expand=True)

# lbl_rata_rata = tk.Label(frame_grafik, text="Rata-rata Mood: ", font=("Helvetica", 12, "bold"))
# lbl_rata_rata.pack()
lbl_kondisi_mood = tk.Label(frame_grafik)
lbl_kondisi_mood.pack(pady=1)

# Membuat grafik dengan matplotlib
fig, ax = plt.subplots(figsize=(5, 4))
canvas = FigureCanvasTkAgg(fig, master=frame_grafik)
canvas.get_tk_widget().pack(fill="both", expand=True)

notebook.add(frame_grafik, text="Grafik Mood")

# Tab Lihat Aktivitas
frame_lihat_aktivitas = tk.Frame(notebook)
tk.Label(frame_lihat_aktivitas, text="Lihat Aktivitas").pack()

aktivitas_display = tk.Text(frame_lihat_aktivitas, height=20, state="disabled")
aktivitas_display.pack(pady=10, padx=10, fill="both", expand=True)
notebook.add(frame_lihat_aktivitas, text="Lihat Aktivitas")


notebook.bind("<<NotebookTabChanged>>", tampilkan_aktivitas_langsung)

# -- Frame Logout --
frame_logout = tk.Frame(notebook)
tk.Label(frame_logout, text="Logout").pack(pady=20)
btn_logout = tk.Button(frame_logout, text="Logout", command=logout)
btn_logout.pack(pady=5)

btn_exit_logout = tk.Button(frame_logout, text="Exit", command=exit_app)
btn_exit_logout.pack(pady=5)

notebook.add(frame_logout, text="Logout")
# -- Frame Logout End --

disable_tabs()
root.mainloop() #Inisialisasi
# ----------------------- GUI END -----------------------