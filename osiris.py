import customtkinter as ctk
import random
import threading
import time
import psutil
import os
import webbrowser

class ProjectCorreia(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- CONFIGURAÇÕES DE JANELA ---
        self.overrideredirect(True) 
        largura, altura = 1100, 700
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")
        self.configure(fg_color="#0a0b10")

        self.offset_x = 0
        self.offset_y = 0
        self.id_piscar = None
        self.current_frame = None

        # 1. BARRA LATERAL
        self.sidebar = ctk.CTkFrame(self, width=80, fg_color="#101117", corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.bind("<Button-1>", self.capturar_posicao)
        self.sidebar.bind("<B1-Motion>", self.mover_janela)

        ctk.CTkLabel(self.sidebar, text="C", font=("Impact", 36), text_color="#1eaedb").pack(pady=30)
        
        icones = ["📊", "🚀", "⚙️"]
        comandos = [self.abrir_aba_status, self.abrir_aba_atalhos, self.abrir_aba_configs]

        for i, icon in enumerate(icones):
            btn = ctk.CTkButton(self.sidebar, text=icon, font=("Arial", 22), 
                                fg_color="transparent", width=50, height=50,
                                command=comandos[i])
            btn.pack(pady=12)

        # 2. PAINEL CENTRAL
        self.main_container = ctk.CTkFrame(self, fg_color="#101117", corner_radius=25, border_width=1, border_color="#1c1e26")
        self.main_container.pack(side="left", expand=True, fill="both", padx=20, pady=20)

        # CANVAS DA MATRIX (Fundo Home)
        self.canvas_matrix = ctk.CTkCanvas(self.main_container, bg="#101117", highlightthickness=0)
        self.canvas_matrix.pack(expand=True, fill="both", padx=10, pady=10)

        # BOTÃO DE FECHAR
        self.btn_close = ctk.CTkButton(self.main_container, text="✕", width=30, height=30, 
                                        fg_color="transparent", hover_color="#ff4444", 
                                        text_color="#3a414d", font=("Arial", 16), command=self.destroy)
        self.btn_close.place(relx=0.98, rely=0.02, anchor="ne")

        # ELEMENTOS HOME
        self.label_welcome = ctk.CTkLabel(self.canvas_matrix, text="WELCOME", font=("Impact", 90), text_color="#1eaedb", bg_color="transparent")
        self.label_welcome.place(relx=0.5, rely=0.5, anchor="center")
        self.label_sistema = ctk.CTkLabel(self.canvas_matrix, text="[ PROJECT CORREIA ]", font=("Impact", 75), text_color="#1eaedb", bg_color="transparent")

        self.label_hw = ctk.CTkLabel(self.main_container, text="CPU: --% | RAM: --%", font=("Consolas", 11), text_color="#1eaedb", bg_color="transparent")
        self.label_hw.place(relx=0.05, rely=0.95, anchor="w")

        self.columns = [0] * 100 
        self.chars = "010101ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        self.animate_matrix()
        self.sequencia_boot()
        threading.Thread(target=self.update_hardware, daemon=True).start()

    # --- LÓGICA DE SISTEMA ---
    def capturar_posicao(self, event):
        self.offset_x = event.x
        self.offset_y = event.y

    def mover_janela(self, event):
        x = self.winfo_x() + (event.x - self.offset_x)
        y = self.winfo_y() + (event.y - self.offset_y)
        self.geometry(f"+{x}+{y}")

    def update_hardware(self):
        while True:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            self.label_hw.configure(text=f"CPU: {cpu}% | RAM: {ram}%")
            time.sleep(1)

    def limpar_tela_central(self):
        self.canvas_matrix.pack_forget()
        if self.id_piscar: self.after_cancel(self.id_piscar)
        if self.current_frame: self.current_frame.destroy()

    def criar_aba_container(self, titulo):
        self.limpar_tela_central()
        self.current_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.current_frame.pack(expand=True, fill="both", padx=20, pady=20)
        ctk.CTkLabel(self.current_frame, text=titulo, font=("Impact", 30), text_color="#1eaedb").pack(pady=10)

    # --- ABA 📊 APPLICATION CONTROL (Visual Steam) ---
    def abrir_aba_status(self):
        self.criar_aba_container("APPLICATION CONTROL")
        scroll_frame = ctk.CTkScrollableFrame(self.current_frame, fg_color="transparent", height=450)
        scroll_frame.pack(fill="both", expand=True, padx=10)

        apps = [
            ("OPERA GX", "opera.exe", "opera.exe", "#ff1b2d"),
            ("YOUTUBE", "https://www.youtube.com", "browser", "#ff0000"),
            ("STEAM", "steam://open/main", "steam.exe", "#171d24"),
            ("FIVEM", "fivem://connect/", "FiveM.exe", "#ff8000"),
            ("DISCORD", "discord.exe", "Discord.exe", "#5865f2"),
            ("EPIC GAMES", "com.epicgames.launcher://", "EpicGamesLauncher.exe", "#2a2a2a")
        ]

        row, col = 0, 0
        for nome, cmd, proc, cor in apps:
            card = ctk.CTkFrame(scroll_frame, fg_color="#16181f", corner_radius=15, border_width=1, border_color="#1eaedb")
            card.grid(row=row, column=col, padx=15, pady=15)
            img_box = ctk.CTkFrame(card, fg_color=cor, corner_radius=10, width=160, height=100)
            img_box.pack(pady=15, padx=20)
            ctk.CTkLabel(img_box, text=nome[0], font=("Impact", 50), text_color="white").place(relx=0.5, rely=0.5, anchor="center")
            ctk.CTkLabel(card, text=nome, font=("Consolas", 14, "bold"), text_color="white").pack()
            btn_f = ctk.CTkFrame(card, fg_color="transparent")
            btn_f.pack(pady=10)
            ctk.CTkButton(btn_f, text="OPEN", fg_color="#1eaedb", text_color="#0a0b10", width=65, height=28, command=lambda c=cmd: self.lancar_app(c)).pack(side="left", padx=5)
            ctk.CTkButton(btn_f, text="KILL", fg_color="#ff4444", text_color="white", width=65, height=28, command=lambda p=proc: self.matar_app(p)).pack(side="left", padx=5)
            col += 1
            if col > 2: col = 0; row += 1

    def lancar_app(self, comando):
        try:
            if "http" in comando or "://" in comando: webbrowser.open(comando)
            else: os.system(f'start "" {comando}')
        except: pass

    def matar_app(self, processo):
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and processo.lower() in proc.info['name'].lower(): proc.kill()
            except: pass

    # --- ABA 🚀 NUCLEAR CLEANER ROCKSTAR (Vínculos e Cache) ---
    def abrir_aba_atalhos(self):
        self.criar_aba_container("DEEP MAINTENANCE")
        main_purge_frame = ctk.CTkFrame(self.current_frame, fg_color="#16181f", corner_radius=15, border_width=1, border_color="#1eaedb")
        main_purge_frame.pack(pady=10, padx=20, fill="both", expand=True)

        self.btn_nuclear = ctk.CTkButton(main_purge_frame, text="☢️ EXECUTE NUCLEAR CLEANER ROCKSTAR", 
                                         fg_color="#1eaedb", text_color="#0a0b10", font=("Impact", 20),
                                         width=500, height=70, command=self.executar_limpeza_total)
        self.btn_nuclear.pack(pady=(20, 5))
        
        ctk.CTkLabel(main_purge_frame, text="WARNING: Full purge including Rockstar and Social Club caches.", 
                     font=("Consolas", 11), text_color="#ff4444").pack()

        grid_limpeza = ctk.CTkFrame(main_purge_frame, fg_color="transparent")
        grid_limpeza.pack(pady=10, fill="x", padx=40)

        opcoes = [
            ("🧹 ROCKSTAR CACHE", self.limpar_rockstar),
            ("🌐 FLUSH DNS", self.limpar_dns),
            ("📂 DELETE LOGS", self.limpar_logs),
            ("⚡ OPTIMIZE RAM", self.otimizar_ram)
        ]

        row, col = 0, 0
        for texto, func in opcoes:
            ctk.CTkButton(grid_limpeza, text=texto, font=("Consolas", 12, "bold"),
                          fg_color="#1c1e26", border_width=1, border_color="#1eaedb",
                          width=200, height=40, command=func).grid(row=row, column=col, padx=10, pady=8)
            col += 1
            if col > 1: col = 0; row += 1

        ctk.CTkButton(main_purge_frame, text="🔗 UNLINK FIVEM (XBOX/ROCKSTAR)", font=("Impact", 16),
                      fg_color="#ff8000", text_color="white", width=420, height=50, 
                      command=self.unlink_fivem).pack(pady=15)

    def executar_limpeza_total(self):
        self.btn_nuclear.configure(state="disabled", text="RUNNING NUCLEAR PURGE...")
        def run():
            self.limpar_rockstar(); self.limpar_dns(); self.limpar_logs()
            time.sleep(2)
            self.btn_nuclear.configure(state="normal", text="✅ SYSTEM TOTALLY PURIFIED")
        threading.Thread(target=run, daemon=True).start()

    def limpar_rockstar(self):
        paths = [os.path.expandvars(r"%LocalAppData%\Rockstar Games\GTA V\cache"), os.path.expandvars(r"%AppData%\Rockstar Games\Social Club")]
        for p in paths:
            if os.path.exists(p): os.system(f'rmdir /s /q "{p}"')

    def limpar_dns(self): os.system("ipconfig /flushdns")

    def limpar_logs(self): os.system(r'del /q /f /s %TEMP%\*')

    def otimizar_ram(self): pass

    def unlink_fivem(self):
        user_p = os.environ.get('USERPROFILE')
        paths = [os.path.join(user_p, "AppData", "Local", "DigitalEntitlements"), os.path.join(user_p, "AppData", "Roaming", "CitizenFX")]
        for p in paths:
            if os.path.exists(p): os.system(f'rmdir /s /q "{p}"')
        os.system('powershell "Get-ItemProperty -Path \'HKCU:\\Software\\CitizenFX\\FiveM\' | Remove-ItemProperty -Name \'rosalind:userId\' -ErrorAction SilentlyContinue"')
        print("[SUCCESS]: FiveM Unlinked. Logout from Xbox App now.")

    # --- ABA CONFIGS ---
    def abrir_aba_configs(self):
        self.criar_aba_container("CORE SETTINGS")
        ctk.CTkButton(self.current_frame, text="RELOAD HOME", command=self.reset_home, fg_color="#1eaedb", text_color="#0a0b10").pack(pady=10)

    # --- HOME E ANIMAÇÕES ---
    def reset_home(self):
        if self.current_frame: self.current_frame.destroy()
        self.canvas_matrix.pack(expand=True, fill="both", padx=10, pady=10)
        self.mostrar_projeto()

    def animate_matrix(self):
        self.canvas_matrix.delete("drop")
        for i, y in enumerate(self.columns):
            char = random.choice(self.chars)
            x = i * 15
            self.canvas_matrix.create_text(x, y, text=char, fill="#0b3d4d", font=("Consolas", 10), tags="drop")
            if y > 700 or random.random() > 0.95: self.columns[i] = 0
            else: self.columns[i] = y + 25
        self.after(50, self.animate_matrix)

    def sequencia_boot(self): self.after(2000, self.mostrar_projeto)

    def mostrar_projeto(self):
        self.label_welcome.place_forget()
        self.label_sistema.place(relx=0.5, rely=0.5, anchor="center")
        self.loop_piscar_continuo()

    def loop_piscar_continuo(self):
        for i in range(4):
            self.after(i*60, lambda: self.label_sistema.configure(text_color="#101117"))
            self.after(i*60 + 30, lambda: self.label_sistema.configure(text_color="#1eaedb"))
        self.id_piscar = self.after(3000, self.loop_piscar_continuo)

if __name__ == "__main__":
    app = ProjectCorreia()
    app.mainloop()