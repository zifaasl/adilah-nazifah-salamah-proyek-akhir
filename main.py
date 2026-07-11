import os
import json
import calendar
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox


class DigitalTimeCapsuleApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Digital Time Capsule")
        self.geometry("760x620")
        self.minsize(720, 560)
        self.configure(bg="#edf4ff")

        self.messages_file = os.path.join(os.getcwd(), "messages.json")
        self.messages = self.load_messages()

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("Primary.TButton", background="#2563eb", foreground="white",
                             font=("Segoe UI", 10, "bold"), padding=(12, 10), relief="flat",
                             borderwidth=0)
        self.style.map("Primary.TButton",
                       background=[("active", "#1d4ed8")],
                       foreground=[("active", "white")],
                       relief=[("active", "flat")])
        self.style.configure("Primary.TEntry", fieldbackground="#ffffff", foreground="#0f172a",
                             insertcolor="#1d4ed8", padding=10)

        # Kontainer utama untuk menampung semua halaman (Frame)
        self.container = tk.Frame(self, bg="#edf4ff")
        self.container.pack(fill="both", expand=True)

        # Dictionary untuk menyimpan halaman
        self.frames = {}

        # Inisialisasi halaman-halaman
        for F in (LoginFrame, DashboardFrame):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginFrame")

    def show_frame(self, page_name):
        """Fungsi untuk berpindah halaman (mirip routing)"""
        frame = self.frames[page_name]
        if page_name == "DashboardFrame":
            frame.refresh_message_list()
        frame.tkraise()

    def load_messages(self):
        if not os.path.exists(self.messages_file):
            return []

        try:
            with open(self.messages_file, "r", encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_messages(self):
        with open(self.messages_file, "w", encoding="utf-8") as file:
            json.dump(self.messages, file, indent=2, ensure_ascii=False)

    def add_message(self, penerima, tanggal, pesan):
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.messages.append({
            "penerima": penerima,
            "tanggal": tanggal,
            "pesan": pesan,
            "created_at": created_at
        })
        self.save_messages()

        dashboard = self.frames.get("DashboardFrame")
        if dashboard is not None:
            dashboard.refresh_message_list()


class LoginFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#edf4ff")
        self.controller = controller

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        card = tk.Frame(
            self,
            bg="#ffffff",
            padx=28,
            pady=26,
            highlightbackground="#dbeafe",
            highlightthickness=1
        )
        card.grid(row=0, column=0, padx=80, pady=40, sticky="nsew")

        tk.Label(
            card,
            text="Login Time Capsule",
            font=("Segoe UI", 20, "bold"),
            bg="#ffffff",
            fg="#1d4ed8"
        ).pack(pady=(0, 24))

        tk.Label(card, text="Username", bg="#ffffff", fg="#475569",
                 font=("Segoe UI", 10, "bold"), justify="left").pack(anchor="w", pady=(0, 4))
        self.ent_user = ttk.Entry(card, width=36, style="Primary.TEntry", justify="left")
        self.ent_user.pack(fill="x", pady=(0, 12))

        tk.Label(card, text="Password", bg="#ffffff", fg="#475569",
                 font=("Segoe UI", 10, "bold"), justify="left").pack(anchor="w", pady=(0, 4))
        self.ent_pass = ttk.Entry(card, width=36, show="*", style="Primary.TEntry", justify="left")
        self.ent_pass.pack(fill="x")

        ttk.Button(card, text="Masuk Ruang Privat", style="Primary.TButton",
                   command=self.cek_login).pack(fill="x", pady=(20, 0))

    def cek_login(self):
        USER_VALID = "admin"
        PASS_VALID = "kapsul2004"

        if self.ent_user.get() == USER_VALID and self.ent_pass.get() == PASS_VALID:
            self.controller.show_frame("DashboardFrame")
        else:
            messagebox.showerror("Error", "Username atau Password salah!")


class DatePickerDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Pilih Tanggal")
        self.geometry("320x320")
        self.resizable(False, False)
        self.transient(parent)
        self.configure(bg="#ffffff")

        self.selected_date = None
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month

        header = tk.Frame(self, bg="#ffffff")
        header.pack(fill="x", padx=12, pady=(12, 8))

        tk.Button(header, text="<", width=4, bg="#dbeafe", fg="#1d4ed8",
                  relief="flat", command=self.prev_month).pack(side="left")
        self.month_label = tk.Label(header, text="", font=("Segoe UI", 11, "bold"),
                                    bg="#ffffff", fg="#1d4ed8")
        self.month_label.pack(side="left", expand=True)
        tk.Button(header, text=">", width=4, bg="#dbeafe", fg="#1d4ed8",
                  relief="flat", command=self.next_month).pack(side="right")

        self.calendar_frame = tk.Frame(self, bg="#ffffff")
        self.calendar_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        for index, day_name in enumerate(self.day_names):
            tk.Label(self.calendar_frame, text=day_name, width=4, font=("Segoe UI", 9, "bold"),
                     bg="#eff6ff", fg="#1d4ed8").grid(row=0, column=index, padx=2, pady=2)

        self.day_buttons = []
        self.refresh_calendar()

    def prev_month(self):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.refresh_calendar()

    def next_month(self):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.refresh_calendar()

    def refresh_calendar(self):
        self.month_label.config(text=f"{calendar.month_name[self.current_month]} {self.current_year}")

        for button in self.day_buttons:
            button.destroy()
        self.day_buttons.clear()

        month_days = calendar.monthcalendar(self.current_year, self.current_month)
        for row_index, week in enumerate(month_days, start=1):
            for col_index, day in enumerate(week):
                if day == 0:
                    btn = tk.Button(self.calendar_frame, text="", width=4, state="disabled", bg="#ffffff")
                else:
                    btn = tk.Button(self.calendar_frame, text=str(day), width=4, bg="#ffffff", fg="#0f172a",
                                    relief="flat", command=lambda selected_day=day: self.select_date(selected_day))
                btn.grid(row=row_index, column=col_index, padx=2, pady=2)
                self.day_buttons.append(btn)

    def select_date(self, day):
        self.selected_date = date(self.current_year, self.current_month, day)
        self.destroy()


class DashboardFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#edf4ff")
        self.controller = controller

        self.columnconfigure(0, weight=1)

        tk.Label(
            self,
            text="Digital Time Capsule",
            font=("Segoe UI", 24, "bold"),
            bg="#edf4ff",
            fg="#1d4ed8"
        ).pack(pady=(34, 4))

        tk.Label(
            self,
            text="Rekam hari ini, simpan untuk masa futur.",
            font=("Segoe UI", 11),
            bg="#edf4ff",
            fg="#64748b"
        ).pack(pady=(0, 8))

        self.clock_label = tk.Label(
            self,
            text="",
            font=("Segoe UI", 14, "bold"),
            bg="#edf4ff",
            fg="#1d4ed8"
        )
        self.clock_label.pack(pady=(0, 18))

        self.update_clock()

        card = tk.Frame(
            self,
            bg="#ffffff",
            padx=24,
            pady=22,
            highlightbackground="#c7d2fe",
            highlightthickness=1
        )
        card.pack(fill="x", padx=50)
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)

        tk.Label(card, text="Tulis Pesan Berharga", font=("Segoe UI", 16, "bold"),
                 bg="#ffffff", fg="#1e3a8a", justify="center").grid(row=0, column=0, columnspan=2,
                                                                         sticky="ew", pady=(0, 14))

        fields = tk.Frame(card, bg="#ffffff")
        fields.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        fields.columnconfigure(0, weight=1)
        fields.columnconfigure(1, weight=1)

        recipient_frame = tk.Frame(fields, bg="#ffffff")
        recipient_frame.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        tk.Label(recipient_frame, text="Kepada", bg="#ffffff", fg="#475569",
                 font=("Segoe UI", 10, "bold"), justify="left").pack(anchor="w")
        self.ent_penerima = ttk.Entry(recipient_frame, width=24, style="Primary.TEntry", justify="left")
        self.ent_penerima.pack(fill="x", pady=(4, 0))

        date_frame = tk.Frame(fields, bg="#ffffff")
        date_frame.grid(row=0, column=1, padx=(8, 0), sticky="ew")
        tk.Label(date_frame, text="Tanggal Buka", bg="#ffffff", fg="#475569",
                 font=("Segoe UI", 10, "bold"), justify="left").pack(anchor="w")

        self.date_input_frame = tk.Frame(date_frame, bg="#ffffff")
        self.date_input_frame.pack(fill="x", pady=(4, 0))
        self.ent_tanggal = ttk.Entry(self.date_input_frame, width=18, style="Primary.TEntry", justify="left")
        self.ent_tanggal.pack(side="left", fill="x", expand=True)
        tk.Button(self.date_input_frame, text="📅", width=4, bg="#dbeafe", fg="#1d4ed8",
                  relief="flat", command=self.open_date_picker).pack(side="left", padx=(6, 0))

        tk.Label(card, text="Pesan", bg="#ffffff", fg="#475569",
                 font=("Segoe UI", 10, "bold"), justify="left").grid(row=2, column=0, columnspan=2,
                                                                           sticky="ew", pady=(0, 6))

        self.txt_pesan = tk.Text(
            card,
            height=6,
            width=50,
            bg="#f8fbff",
            fg="#0f172a",
            insertbackground="#1d4ed8",
            relief="flat",
            bd=1,
            highlightbackground="#c7d2fe",
            highlightthickness=1
        )
        self.txt_pesan.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        self.txt_pesan.configure(wrap="word")

        ttk.Button(card, text="Kunci Kapsul Sekarang 🔒", style="Primary.TButton",
                   command=self.tanam_kapsul).grid(row=4, column=0, columnspan=2, sticky="ew")

        list_frame = tk.LabelFrame(
            self,
            text="Kotak Memori Masuk 📥",
            bg="#f8fbff",
            fg="#1d4ed8",
            font=("Segoe UI", 11, "bold"),
            padx=10,
            pady=10
        )
        list_frame.pack(fill="both", expand=True, padx=50, pady=(20, 30))

        self.tree = ttk.Treeview(list_frame, columns=("penerima", "tanggal", "created_at", "pesan"), show="headings", height=6)
        self.tree.heading("penerima", text="Kepada")
        self.tree.heading("tanggal", text="Tanggal Buka")
        self.tree.heading("created_at", text="Waktu Dibuat")
        self.tree.heading("pesan", text="Pesan")
        self.tree.column("penerima", width=110, anchor="center")
        self.tree.column("tanggal", width=110, anchor="center")
        self.tree.column("created_at", width=150, anchor="center")
        self.tree.column("pesan", width=280)
        self.tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.refresh_message_list()

    def update_clock(self):
        now = datetime.now()
        time_text = now.strftime("%H:%M:%S")
        date_text = now.strftime("%A, %d %B %Y")
        self.clock_label.config(text=f"{date_text}\n{time_text}")
        self.after(1000, self.update_clock)

    def open_date_picker(self):
        picker = DatePickerDialog(self)
        self.wait_window(picker)
        if picker.selected_date is not None:
            self.ent_tanggal.delete(0, "end")
            self.ent_tanggal.insert(0, picker.selected_date.strftime("%Y-%m-%d"))

    def refresh_message_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.controller.messages:
            self.tree.insert("", "end", values=("", "", "", "Belum ada pesan yang tersimpan."))
            return

        for message in reversed(self.controller.messages):
            self.tree.insert(
                "",
                "end",
                values=(
                    message.get("penerima", ""),
                    message.get("tanggal", ""),
                    message.get("created_at", ""),
                    message.get("pesan", "")
                )
            )

    def tanam_kapsul(self):
        penerima = self.ent_penerima.get().strip()
        tanggal = self.ent_tanggal.get().strip()
        pesan = self.txt_pesan.get("1.0", "end").strip()

        if not penerima or not tanggal or not pesan:
            messagebox.showwarning("Lengkapi data", "Isi penerima, tanggal buka, dan pesan terlebih dahulu.")
            return

        self.controller.add_message(penerima, tanggal, pesan)
        self.ent_penerima.delete(0, "end")
        self.ent_tanggal.delete(0, "end")
        self.txt_pesan.delete("1.0", "end")
        messagebox.showinfo("Kunci", f"Pesan telah dikunci untuk {penerima} dan akan dibuka pada {tanggal}.")


if __name__ == "__main__":
    app = DigitalTimeCapsuleApp()
    app.mainloop()