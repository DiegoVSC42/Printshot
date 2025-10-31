"""
Aplicação principal de captura de tela
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import subprocess
import platform

# Importa os módulos
from config_manager import ConfigManager
from screen_capture import ScreenCapture
from area_selector import AreaSelector
from preview_window import PreviewWindow

class ScreenCaptureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Captura de Área Fixa - Chrome DevTools")
        self.root.geometry("520x600")
        
        # Inicializa módulos
        self.config_manager = ConfigManager()
        self.screen_capture = ScreenCapture()
        self.preview = PreviewWindow()
        
        # Carrega coordenadas
        self.area_coords = self.config_manager.load_coords()
        
        self.create_widgets()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        title_label = ttk.Label(main_frame, text="Captura de Tela - Área Fixa", 
                                font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Informações da área selecionada
        info_frame = ttk.LabelFrame(main_frame, text="Área de Captura", padding="10")
        info_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        if self.area_coords:
            coords_text = f"X: {self.area_coords['x']}, Y: {self.area_coords['y']}\n"
            coords_text += f"Largura: {self.area_coords['width']}px, Altura: {self.area_coords['height']}px"
            status_text = "✓ Área configurada"
            status_color = "green"
        else:
            coords_text = "Nenhuma área selecionada"
            status_text = "⚠ Configure a área primeiro"
            status_color = "orange"
        
        self.coords_label = ttk.Label(info_frame, text=coords_text)
        self.coords_label.grid(row=0, column=0, pady=5)
        
        self.status_label = ttk.Label(info_frame, text=status_text, 
                                      foreground=status_color, font=("Arial", 10, "bold"))
        self.status_label.grid(row=1, column=0, pady=5)
        
        # Frame de ajuste fino
        self.adjust_frame = ttk.LabelFrame(main_frame, text="⚙️ Ajuste Fino", padding="10")
        self.adjust_frame.grid(row=2, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        # Variáveis de ajuste
        self.x_var = tk.IntVar(value=self.area_coords['x'] if self.area_coords else 0)
        self.y_var = tk.IntVar(value=self.area_coords['y'] if self.area_coords else 0)
        self.width_var = tk.IntVar(value=self.area_coords['width'] if self.area_coords else 360)
        self.height_var = tk.IntVar(value=self.area_coords['height'] if self.area_coords else 740)
        
        # X
        ttk.Label(self.adjust_frame, text="X:").grid(row=0, column=0, sticky=tk.W, padx=5)
        x_spinbox = ttk.Spinbox(self.adjust_frame, from_=-5000, to=5000, 
                                textvariable=self.x_var, width=10,
                                command=self.on_adjust_change)
        x_spinbox.grid(row=0, column=1, padx=5)
        x_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Y
        ttk.Label(self.adjust_frame, text="Y:").grid(row=0, column=2, sticky=tk.W, padx=5)
        y_spinbox = ttk.Spinbox(self.adjust_frame, from_=-5000, to=5000, 
                                textvariable=self.y_var, width=10,
                                command=self.on_adjust_change)
        y_spinbox.grid(row=0, column=3, padx=5)
        y_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Largura
        ttk.Label(self.adjust_frame, text="Largura:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        width_spinbox = ttk.Spinbox(self.adjust_frame, from_=1, to=5000, 
                                    textvariable=self.width_var, width=10,
                                    command=self.on_adjust_change)
        width_spinbox.grid(row=1, column=1, padx=5, pady=5)
        width_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Altura
        ttk.Label(self.adjust_frame, text="Altura:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        height_spinbox = ttk.Spinbox(self.adjust_frame, from_=1, to=5000, 
                                     textvariable=self.height_var, width=10,
                                     command=self.on_adjust_change)
        height_spinbox.grid(row=1, column=3, padx=5, pady=5)
        height_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Botões de ajuste
        adjust_btn_frame = ttk.Frame(self.adjust_frame)
        adjust_btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(adjust_btn_frame, text="👁️ Visualizar Área", 
                  command=self.show_preview).grid(row=0, column=0, padx=5)
        ttk.Button(adjust_btn_frame, text="💾 Salvar Ajustes", 
                  command=self.save_adjustments).grid(row=0, column=1, padx=5)
        
        if not self.area_coords:
            self.disable_adjust_controls()
        
        # Botões principais
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="📐 Selecionar Área", 
                  command=self.start_selection, width=25).grid(row=0, column=0, pady=5)
        
        self.capture_btn = ttk.Button(button_frame, text="📸 Capturar Tela", 
                                      command=self.capture_screen, width=25)
        self.capture_btn.grid(row=1, column=0, pady=5)
        
        if not self.area_coords:
            self.capture_btn.config(state="disabled")
        
        # Frame para opções de salvamento
        save_frame = ttk.LabelFrame(main_frame, text="Opções de Salvamento", padding="10")
        save_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        self.save_path_var = tk.StringVar(value=os.path.join(os.getcwd(), "capturas"))
        
        ttk.Label(save_frame, text="Pasta de destino:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(save_frame)
        path_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        ttk.Entry(path_frame, textvariable=self.save_path_var, width=30).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(path_frame, text="📁", command=self.choose_folder, width=3).grid(row=0, column=1)
        
        # Botão para abrir pasta
        self.open_folder_btn = ttk.Button(save_frame, text="📂 Abrir Pasta de Capturas", 
                                         command=self.open_captures_folder, width=30)
        self.open_folder_btn.grid(row=2, column=0, pady=10)
        
        # Instruções
        instructions = """
Instruções:
1. Clique em "Selecionar Área" e marque a região
2. Use os ajustes finos para refinar as coordenadas
3. Clique em "Visualizar Área" para ver o preview
4. Use "Capturar Tela" para tirar prints
5. Clique em "Abrir Pasta" para ver as capturas
        """
        ttk.Label(main_frame, text=instructions, justify=tk.LEFT, 
                 foreground="gray", font=("Arial", 9)).grid(row=5, column=0, columnspan=2, pady=10)
    
    def on_adjust_change(self):
        """Atualiza o preview quando os valores mudam"""
        if self.preview.is_open():
            self.preview.update(
                self.x_var.get(),
                self.y_var.get(),
                self.width_var.get(),
                self.height_var.get()
            )
    
    def show_preview(self):
        """Mostra preview da área selecionada"""
        self.preview.show(
            self.x_var.get(),
            self.y_var.get(),
            self.width_var.get(),
            self.height_var.get()
        )
    
    def save_adjustments(self):
        """Salva os ajustes feitos"""
        self.area_coords = {
            'x': self.x_var.get(),
            'y': self.y_var.get(),
            'width': self.width_var.get(),
            'height': self.height_var.get()
        }
        self.config_manager.save_coords(self.area_coords)
        self.update_interface()
        messagebox.showinfo("Sucesso", "Ajustes salvos com sucesso!")
        self.preview.close()
    
    def start_selection(self):
        """Inicia seleção de área"""
        self.root.iconify()
        self.root.after(500, self._create_selector)
    
    def _create_selector(self):
        """Cria o seletor de área"""
        selector = AreaSelector(self.on_area_selected)
        selector.start_selection()
    
    def on_area_selected(self, x, y, width, height):
        """Callback chamado após seleção de área"""
        self.root.deiconify()
        
        if x is None:
            messagebox.showwarning("Cancelado", "Seleção cancelada ou área muito pequena!")
            return
        
        # Salva coordenadas
        self.area_coords = {
            'x': x,
            'y': y,
            'width': width,
            'height': height
        }
        self.config_manager.save_coords(self.area_coords)
        
        # Atualiza variáveis
        self.x_var.set(x)
        self.y_var.set(y)
        self.width_var.set(width)
        self.height_var.set(height)
        
        messagebox.showinfo("Sucesso", 
                          f"Área configurada!\n\n"
                          f"Posição: ({x}, {y})\n"
                          f"Tamanho: {width}x{height}px\n\n"
                          f"Use 'Ajuste Fino' para refinar!")
        
        self.update_interface()
    
    def update_interface(self):
        """Atualiza interface com novas coordenadas"""
        if self.area_coords:
            coords_text = f"X: {self.area_coords['x']}, Y: {self.area_coords['y']}\n"
            coords_text += f"Largura: {self.area_coords['width']}px, Altura: {self.area_coords['height']}px"
            self.coords_label.config(text=coords_text)
            self.status_label.config(text="✓ Área configurada", foreground="green")
            self.capture_btn.config(state="normal")
            self.enable_adjust_controls()
    
    def enable_adjust_controls(self):
        """Habilita controles de ajuste"""
        for child in self.adjust_frame.winfo_children():
            self._enable_widget(child)
    
    def disable_adjust_controls(self):
        """Desabilita controles de ajuste"""
        for child in self.adjust_frame.winfo_children():
            self._disable_widget(child)
    
    def _enable_widget(self, widget):
        """Habilita um widget recursivamente"""
        try:
            widget.config(state="normal")
        except:
            pass
        if isinstance(widget, (ttk.Frame, tk.Frame)):
            for child in widget.winfo_children():
                self._enable_widget(child)
    
    def _disable_widget(self, widget):
        """Desabilita um widget recursivamente"""
        try:
            widget.config(state="disabled")
        except:
            pass
        if isinstance(widget, (ttk.Frame, tk.Frame)):
            for child in widget.winfo_children():
                self._disable_widget(child)
    
    def choose_folder(self):
        """Escolhe pasta de destino"""
        folder = filedialog.askdirectory()
        if folder:
            self.save_path_var.set(folder)
    
    def open_captures_folder(self):
        """Abre a pasta de capturas no explorador"""
        folder_path = self.save_path_var.get()
        
        # Cria a pasta se não existir
        os.makedirs(folder_path, exist_ok=True)
        
        # Abre a pasta de acordo com o sistema operacional
        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(folder_path)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", folder_path])
            else:  # Linux
                subprocess.run(["xdg-open", folder_path])
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta:\n{str(e)}")
    
    def capture_screen(self):
        """Captura a área definida"""
        if not self.area_coords:
            messagebox.showerror("Erro", "Configure a área primeiro!")
            return
        
        try:
            filepath = self.screen_capture.capture_area(
                self.area_coords['x'],
                self.area_coords['y'],
                self.area_coords['width'],
                self.area_coords['height'],
                self.save_path_var.get()
            )
            
            result = messagebox.askquestion("Sucesso", 
                              f"Captura salva!\n\n{filepath}\n\n"
                              f"Deseja visualizar a imagem?",
                              icon='info')
            
            if result == 'yes':
                try:
                    system = platform.system()
                    if system == "Windows":
                        os.startfile(filepath)
                    elif system == "Darwin":
                        subprocess.run(["open", filepath])
                    else:
                        subprocess.run(["xdg-open", filepath])
                except:
                    messagebox.showinfo("Aviso", "Não foi possível abrir a imagem automaticamente.")
                    
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao capturar tela:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ScreenCaptureApp(root)
    root.mainloop()