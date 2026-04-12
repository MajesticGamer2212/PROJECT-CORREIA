import customtkinter as ctk
import random
import threading
import time
import psutil
import os
import webbrowser
from tkinter import messagebox  # Essencial para as caixinhas de mensagem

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
        
        # Permitir arrastar pela sidebar
        self.sidebar.bind("<Button-1>", self.capturar_posicao)
        self.sidebar.bind("<B1-Motion>", self.mover_janela)

        ctk.CTkLabel(self.sidebar, text="C", font=("Impact", 36), text_color="#1eaedb").pack(pady=30)
        
        # CORREÇÃO: Mapeamento de ícones para as funções existentes
        icones_config = [
            ("📊", self.abrir_aba_status),
            ("🚀", self.abrir_aba_spoofer),
            ("⚙️", self.abrir_aba_configs)
        ]

        for icon, comando in icones_config:
            btn = ctk.CTkButton(self.sidebar, text=icon, font=("Arial", 22),
                                fg_color="transparent", width=50, height=50,
                                hover_color="#1c1e26", command=comando)
            btn.pack(pady=12)

        # 2. PAINEL CENTRAL
        self.main_container = ctk.CTkFrame(self, fg_color="#101117", corner_radius=25, border_width=1, border_color="#1c1e26")
        self.main_container.pack(side="left", expand=True, fill="both", padx=20, pady=20)

        # CANVAS DA MATRIX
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

    # --- LÓGICA DE MOVIMENTAÇÃO ---
    def capturar_posicao(self, event):
        self.offset_x = event.x
        self.offset_y = event.y

    def mover_janela(self, event):
        x = self.winfo_x() + (event.x - self.offset_x)
        y = self.winfo_y() + (event.y - self.offset_y)
        self.geometry(f"+{x}+{y}")

    def update_hardware(self):
        while True:
            try:
                cpu = psutil.cpu_percent()
                ram = psutil.virtual_memory().percent
                self.label_hw.configure(text=f"CPU: {cpu}% | RAM: {ram}%")
            except: pass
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
        self.btn_close.lift() # Garante que o X fica por cima

   # --- ABA 📊 APPLICATION CONTROL (CATEGORIZADO) ---
    def abrir_aba_status(self):
        self.criar_aba_container("APPLICATION CONTROL")
        
        scroll = ctk.CTkScrollableFrame(self.current_frame, fg_color="transparent", height=480)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # Dicionário organizado por categorias
        categorias = {
            "🌐 NAVEGADORES E WEB": [
                {"icone": "🌐", "nome": "OPERA GX", "desc": "Navegador Gamer.", "cmd": "opera.exe", "proc": "opera.exe"},
                {"icone": "🎬", "nome": "YOUTUBE", "desc": "Plataforma de vídeo.", "cmd": "https://www.youtube.com", "proc": "browser"}
            ],
            "🎮 GAMING & LAUNCHERS": [
                {"icone": "🎮", "nome": "STEAM", "desc": "Biblioteca de jogos.", "cmd": "steam://open/main", "proc": "steam.exe"},
                {"icone": "🚗", "nome": "FIVEM", "desc": "Multiplayer GTA V.", "cmd": "fivem://connect/", "proc": "FiveM.exe"},
                {"icone": "🚀", "nome": "EPIC GAMES", "desc": "Epic Launcher.", "cmd": "com.epicgames.launcher://", "proc": "EpicGamesLauncher.exe"}
            ],
            "🛠️ SISTEMA E COMUNICAÇÃO": [
                {"icone": "💬", "nome": "DISCORD", "desc": "Chat e Comunidade.", "cmd": "discord.exe", "proc": "Discord.exe"},
                {"icone": "🛡️", "nome": "MYSTERIUM", "desc": "Serviços Mysterium.", "cmd": "mysterium.exe", "proc": "mysterium.exe"}
            ]
        }

        for nome_cat, apps in categorias.items():
            # Título da Categoria
            ctk.CTkLabel(scroll, text=nome_cat, font=("Consolas", 12, "bold"), 
                         text_color="#3a414d").pack(anchor="w", padx=15, pady=(15, 5))

            for app in apps:
                # Card Horizontal
                card = ctk.CTkFrame(scroll, fg_color="#101117", corner_radius=12, border_width=1, border_color="#1c1e26")
                card.pack(fill="x", pady=5, padx=10)

                # Esquerda: Ícone e Texto
                info = ctk.CTkFrame(card, fg_color="transparent")
                info.pack(side="left", padx=15, pady=10)

                ctk.CTkLabel(info, text=app["icone"], font=("Arial", 25), text_color="white").pack(side="left", padx=(0, 15))
                
                txt_area = ctk.CTkFrame(info, fg_color="transparent")
                txt_area.pack(side="left")
                ctk.CTkLabel(txt_area, text=app["nome"], font=("Consolas", 14, "bold"), text_color="#1eaedb", anchor="w").pack(fill="x")
                ctk.CTkLabel(txt_area, text=app["desc"], font=("Consolas", 10), text_color="#707a8c", anchor="w").pack(fill="x")

                # Direita: Botões
                btn_area = ctk.CTkFrame(card, fg_color="transparent")
                btn_area.pack(side="right", padx=15)

                ctk.CTkButton(btn_area, text="OPEN", font=("Consolas", 11, "bold"),
                              fg_color="#1eaedb", text_color="#0a0b10", width=70, height=28,
                              command=lambda c=app["cmd"]: self.lancar_app(c)).pack(side="left", padx=4)

                ctk.CTkButton(btn_area, text="KILL", font=("Consolas", 11, "bold"),
                              fg_color="#1c1e26", border_width=1, border_color="#ff4444",
                              text_color="#ff4444", hover_color="#ff4444", width=70, height=28,
                              command=lambda p=app["proc"]: self.matar_app(p)).pack(side="left", padx=4)

        self.btn_close.lift()

    # --- ABA 🚀 DEEP MAINTENANCE ---
    def abrir_aba_spoofer(self):
        self.criar_aba_container("SPOOFING & MAINTENANCE")
        scroll = ctk.CTkScrollableFrame(self.current_frame, fg_color="transparent", height=480)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        opcoes = [
            {"icone": "🧬", "nome": "DEEP SPOOF GUID", "desc": "Altera IDs de hardware do Windows.", "cmd": self.deep_spoof_guid},
            {"icone": "📡", "nome": "NETWORK RESET", "desc": "Limpa cache DNS e protocolos de rede.", "cmd": self.limpar_dns},
            {"icone": "🧹", "nome": "CLEANER & LOGS", "desc": "Elimina ficheiros temporários e vestígios.", "cmd": self.limpar_logs},
            {"icone": "🔗", "nome": "UNLINK ROCKSTAR", "desc": "Desvincula DigitalEntitlements e Xbox.", "cmd": self.unlink_rockstar},
            {"icone": "🛡️", "nome": "BLOCK TELEMETRY", "desc": "Bloqueia serviços de monitorização.", "cmd": self.block_telemetry}
        ]

     

        for opt in opcoes:
            card = ctk.CTkFrame(scroll, fg_color="#101117", corner_radius=12, border_width=1, border_color="#1c1e26")
            card.pack(fill="x", pady=8, padx=10)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", padx=15, pady=10)

            # --- A ALTERAÇÃO ESTÁ AQUI (COR BRANCA NO ÍCONE) ---
            ctk.CTkLabel(info, text=opt["icone"], font=("Arial", 28), 
                         text_color="white").pack(side="left", padx=(0, 15)) # <--- ADICIONADO AQUI
            
            txt_area = ctk.CTkFrame(info, fg_color="transparent")
            txt_area.pack(side="left")
            
            # Mantém o título em azul para contraste
            ctk.CTkLabel(txt_area, text=opt["nome"], font=("Consolas", 15, "bold"), text_color="#1eaedb", anchor="w").pack(fill="x")
            
            # Mantém a descrição em cinzento
            ctk.CTkLabel(txt_area, text=opt["desc"], font=("Consolas", 11), text_color="#707a8c", anchor="w").pack(fill="x")

            # Botões EXECUTE mantêm-se como estão
            ctk.CTkButton(card, text="EXECUTE", font=("Consolas", 12, "bold"),
                          fg_color="#1c1e26", border_width=1, border_color="#1eaedb",
                          hover_color="#1eaedb", width=110, height=35,
                          command=opt["cmd"]).pack(side="right", padx=20)
        
        self.btn_fechar.lift() #

    # --- COMANDOS OPERACIONAIS ---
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

    def deep_spoof_guid(self):
        try:
            import winreg, uuid
            new_guid = str(uuid.uuid4())
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "MachineGuid", 0, winreg.REG_SZ, new_guid)
            messagebox.showinfo("SPOOFER", f"✅ GUID Alterado com sucesso!\nNovo ID: {new_guid}")
        except:
            messagebox.showerror("ERRO", "❌ Executa como ADMINISTRADOR para alterar o Registo!")

    def limpar_dns(self):
        os.system("ipconfig /flushdns >nul 2>&1")
        os.system("netsh winsock reset >nul 2>&1")
        messagebox.showinfo("NETWORK", "✅ Protocolos de rede e DNS resetados!")

    def limpar_logs(self):
        os.system(r'del /q /f /s %TEMP%\* >nul 2>&1')
        os.system(r'del /q /f /s C:\Windows\Temp\* >nul 2>&1')
        messagebox.showinfo("CLEANER", "✅ Ficheiros temporários e logs eliminados!")

    def block_telemetry(self):
        os.system('sc stop DiagTrack >nul 2>&1')
        os.system('sc config DiagTrack start= disabled >nul 2>&1')
        messagebox.showinfo("SECURITY", "✅ Telemetria e serviços de rastreio bloqueados!")

    def unlink_rockstar(self):
        os.system('reg delete "HKEY_CURRENT_USER\Software\CitizenFX\FiveM" /v "rosalind:userId" /f >nul 2>&1')
        messagebox.showwarning("UNLINK", "✅ Unlink concluído! Reinicia o PC para validar.")

    def abrir_aba_configs(self):
        self.criar_aba_container("CORE SETTINGS")
        ctk.CTkButton(self.current_frame, text="RELOAD HOME", command=self.reset_home, fg_color="#1eaedb", text_color="#0a0b10").pack(pady=10)

    # --- SISTEMA VISUAL ---
    def reset_home(self):
        self.limpar_tela_central()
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

    def sequencia_boot(self):
        self.after(2000, self.mostrar_projeto)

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