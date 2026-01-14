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
        self.root.geometry("850x650")
        self.root.minsize(750, 600)  # Tamanho mínimo
        
        # Inicializa módulos
        self.config_manager = ConfigManager()
        self.screen_capture = ScreenCapture()
        self.preview = PreviewWindow()
        
        # Carrega coordenadas
        self.area_coords = self.config_manager.load_coords()
        
        # Última captura
        self.last_capture_path = None
        
        # Variáveis de controle de sequência
        self.sequence_counter = 1
        self.sequential_mode = tk.BooleanVar(value=False)
        self.last_folder_path = ""
        
        self.create_widgets()
        
        # Monitora mudança de pasta para resetar contador
        self.save_path_var.trace_add("write", self.on_folder_change)
        
        # Bind para redimensionamento
        self.root.bind('<Configure>', self.on_window_resize)
        
    def create_widgets(self):
        # Container principal
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # COLUNA ESQUERDA (controles)
        left_frame = ttk.Frame(container, width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        # Separador vertical
        separator = ttk.Separator(container, orient=tk.VERTICAL)
        separator.pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # COLUNA DIREITA (preview)
        right_frame = ttk.LabelFrame(container, text="📸 Última Captura", padding="15")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # ===== CONTEÚDO COLUNA ESQUERDA =====
        
        # Título
        title_label = ttk.Label(left_frame, text="Captura de Tela - Área Fixa", 
                                font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Informações da área selecionada
        info_frame = ttk.LabelFrame(left_frame, text="Área de Captura", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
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
        self.coords_label.pack(pady=5)
        
        self.status_label = ttk.Label(info_frame, text=status_text, 
                                      foreground=status_color, font=("Arial", 10, "bold"))
        self.status_label.pack(pady=5)
        
        # Frame de ajuste fino
        self.adjust_frame = ttk.LabelFrame(left_frame, text="⚙️ Ajuste Fino", padding="10")
        self.adjust_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Grid de ajustes
        adjust_grid = ttk.Frame(self.adjust_frame)
        adjust_grid.pack(fill=tk.X)
        
        # Variáveis de ajuste
        self.x_var = tk.IntVar(value=self.area_coords['x'] if self.area_coords else 0)
        self.y_var = tk.IntVar(value=self.area_coords['y'] if self.area_coords else 0)
        self.width_var = tk.IntVar(value=self.area_coords['width'] if self.area_coords else 360)
        self.height_var = tk.IntVar(value=self.area_coords['height'] if self.area_coords else 740)
        
        # Linha 1: X e Y
        ttk.Label(adjust_grid, text="X:").grid(row=0, column=0, sticky=tk.E, padx=(0, 5), pady=5)
        x_spinbox = ttk.Spinbox(adjust_grid, from_=-5000, to=5000, 
                                textvariable=self.x_var, width=12,
                                command=self.on_adjust_change)
        x_spinbox.grid(row=0, column=1, padx=(0, 15), pady=5)
        x_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        ttk.Label(adjust_grid, text="Y:").grid(row=0, column=2, sticky=tk.E, padx=(0, 5), pady=5)
        y_spinbox = ttk.Spinbox(adjust_grid, from_=-5000, to=5000, 
                                textvariable=self.y_var, width=12,
                                command=self.on_adjust_change)
        y_spinbox.grid(row=0, column=3, pady=5)
        y_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Linha 2: Largura e Altura
        ttk.Label(adjust_grid, text="Largura:").grid(row=1, column=0, sticky=tk.E, padx=(0, 5), pady=5)
        width_spinbox = ttk.Spinbox(adjust_grid, from_=1, to=5000, 
                                    textvariable=self.width_var, width=12,
                                    command=self.on_adjust_change)
        width_spinbox.grid(row=1, column=1, padx=(0, 15), pady=5)
        width_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        ttk.Label(adjust_grid, text="Altura:").grid(row=1, column=2, sticky=tk.E, padx=(0, 5), pady=5)
        height_spinbox = ttk.Spinbox(adjust_grid, from_=1, to=5000, 
                                     textvariable=self.height_var, width=12,
                                     command=self.on_adjust_change)
        height_spinbox.grid(row=1, column=3, pady=5)
        height_spinbox.bind('<KeyRelease>', lambda e: self.on_adjust_change())
        
        # Botões de ajuste
        adjust_btn_frame = ttk.Frame(self.adjust_frame)
        adjust_btn_frame.pack(pady=(10, 0))
        
        ttk.Button(adjust_btn_frame, text="👁️ Visualizar Área", 
                  command=self.show_preview, width=18).pack(side=tk.LEFT, padx=5)
        ttk.Button(adjust_btn_frame, text="💾 Salvar Ajustes", 
                  command=self.save_adjustments, width=18).pack(side=tk.LEFT, padx=5)
        
        if not self.area_coords:
            self.disable_adjust_controls()
        
        # Botões principais
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(pady=15)
        
        ttk.Button(button_frame, text="📐 Selecionar Área", 
                  command=self.start_selection, width=30).pack(pady=5)
        
        self.capture_btn = ttk.Button(button_frame, text="📸 Capturar Tela", 
                                      command=self.capture_screen, width=30)
        self.capture_btn.pack(pady=5)
        
        if not self.area_coords:
            self.capture_btn.config(state="disabled")
        
        # Frame para opções de salvamento
        save_frame = ttk.LabelFrame(left_frame, text="Opções de Salvamento", padding="10")
        save_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.save_path_var = tk.StringVar(value=os.path.join(os.getcwd(), "capturas"))
        
        ttk.Label(save_frame, text="Pasta de destino:").pack(anchor=tk.W, pady=(0, 5))
        
        path_frame = ttk.Frame(save_frame)
        path_frame.pack(fill=tk.X)
        
        ttk.Entry(path_frame, textvariable=self.save_path_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(path_frame, text="📁", command=self.choose_folder, width=3).pack(side=tk.LEFT)
        
        # Nome do arquivo customizado
        ttk.Label(save_frame, text="Nome do arquivo (opcional):").pack(anchor=tk.W, pady=(10, 5))
        
        self.file_name_var = tk.StringVar()
        ttk.Entry(save_frame, textvariable=self.file_name_var).pack(fill=tk.X, padx=(0, 5))
        
        # Opção de modo sequencial
        seq_frame = ttk.Frame(save_frame)
        seq_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Checkbutton(seq_frame, text="Ativar Numeração Sequencial", 
                       variable=self.sequential_mode).pack(side=tk.LEFT)
                       
        ttk.Button(seq_frame, text="↺", width=3, 
                  command=self.reset_counter).pack(side=tk.RIGHT)
        # Botão para abrir pasta
        self.open_folder_btn = ttk.Button(save_frame, text="📂 Abrir Pasta de Capturas", 
                                         command=self.open_captures_folder, width=30)
        self.open_folder_btn.pack(pady=(10, 0))
        
        # Instruções
        instructions = """Instruções:
1. Selecione a área na tela
2. Ajuste fino se necessário
3. Capture e veja o preview →"""
        
        inst_label = ttk.Label(left_frame, text=instructions, justify=tk.LEFT, 
                              foreground="gray", font=("Arial", 9))
        inst_label.pack(pady=(10, 0))
        
        # Barra de status (substituindo popups)
        self.status_bar_var = tk.StringVar()
        self.status_bar = ttk.Label(left_frame, textvariable=self.status_bar_var, 
                                   foreground="blue", wraplength=380)
        self.status_bar.pack(pady=(20, 0), fill=tk.X)
        
        # ===== CONTEÚDO COLUNA DIREITA (PREVIEW) =====
        
        # Canvas para mostrar a imagem (proporção 9:16 similar ao celular)
        preview_container = ttk.Frame(right_frame)
        preview_container.pack(fill=tk.BOTH, expand=True)
        
        self.preview_canvas = tk.Canvas(preview_container, 
                                       bg="#2b2b2b", highlightthickness=0)
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Texto inicial
        self.preview_text_id = self.preview_canvas.create_text(
            120, 240,
            text="Nenhuma captura ainda\n\n📷\n\nAs capturas\naparecerão aqui",
            font=("Arial", 11),
            fill="#888888",
            justify=tk.CENTER,
            tags="initial_text"
        )
        
        self.preview_image_id = None
        
    def update_status_bar(self, message, color="black"):
        """Atualiza a barra de status inferior"""
        self.status_bar_var.set(message)
        self.status_bar.config(foreground=color)
        # Limpa mensagem após 5 segundos
        self.root.after(5000, lambda: self.status_bar_var.set("") if self.status_bar_var.get() == message else None)
    
    def on_folder_change(self, *args):
        """Reseta contador quando pasta muda"""
        current_path = self.save_path_var.get()
        if current_path != self.last_folder_path:
            self.sequence_counter = 1
            self.last_folder_path = current_path
            
    def reset_counter(self):
        """Reseta contador manualmente"""
        self.sequence_counter = 1
        # messagebox.showinfo("Sucesso", "Contador sequencial resetado para 1!")
        self.update_status_bar("Contador sequencial resetado para 1!", "blue")
    
    def on_window_resize(self, event):
        """Callback para redimensionamento da janela"""
        # Só processa eventos da janela principal
        if event.widget == self.root:
            # Se houver uma imagem no preview, reposiciona o texto inicial
            if self.preview_text_id and not self.preview_image_id:
                try:
                    canvas_width = self.preview_canvas.winfo_width()
                    canvas_height = self.preview_canvas.winfo_height()
                    self.preview_canvas.coords(self.preview_text_id, 
                                              canvas_width // 2, 
                                              canvas_height // 2)
                except:
                    pass
    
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
        # messagebox.showinfo("Sucesso", "Ajustes salvos com sucesso!")
        self.update_status_bar("Ajustes salvos com sucesso!", "green")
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
            # messagebox.showwarning("Cancelado", "Seleção cancelada ou área muito pequena!")
            self.update_status_bar("Seleção cancelada ou área muito pequena!", "orange")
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
        
        # messagebox.showinfo("Sucesso", 
        #                   f"Área configurada!\n\n"
        #                   f"Posição: ({x}, {y})\n"
        #                   f"Tamanho: {width}x{height}px\n\n"
        #                   f"Use 'Ajuste Fino' para refinar!")
        self.update_status_bar(f"Área configurada: {width}x{height}px em ({x}, {y})", "green")
        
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
        except Exception as e:
            # messagebox.showerror("Erro", f"Não foi possível abrir a pasta:\n{str(e)}")
            self.update_status_bar(f"Erro ao abrir pasta: {str(e)}", "red")
    
    def capture_screen(self):
        """Captura a área definida"""
        if not self.area_coords:
        if not self.area_coords:
            # messagebox.showerror("Erro", "Configure a área primeiro!")
            self.update_status_bar("Erro: Configure a área antes de capturar!", "red")
            return
        
        
        try:
            # Determina o nome do arquivo
            raw_name = self.file_name_var.get()
            final_name = raw_name
            
            # Lógica do modo sequencial
            if self.sequential_mode.get():
                if raw_name and raw_name.strip():
                    # Com prefixo: nome_1.png
                    final_name = f"{raw_name.strip()}_{self.sequence_counter}"
                else:
                    # Sem prefixo: 1.png
                    final_name = str(self.sequence_counter)
                
                # Incrementa contador para a próxima
                self.sequence_counter += 1
            
            filepath = self.screen_capture.capture_area(
                self.area_coords['x'],
                self.area_coords['y'],
                self.area_coords['width'],
                self.area_coords['height'],
                self.save_path_var.get(),
                file_name=final_name
            )
            
            # Salva o caminho da última captura
            self.last_capture_path = filepath
            
            # Atualiza o preview
            self.update_capture_preview(filepath)
            
            # messagebox.showinfo("Sucesso", 
            #                   f"Captura salva!\n\n{os.path.basename(filepath)}")
            self.update_status_bar(f"Captura salva: {os.path.basename(filepath)}", "green")
                    
        except Exception as e:
            # messagebox.showerror("Erro", f"Erro ao capturar tela:\n{str(e)}")
            self.update_status_bar(f"Erro ao capturar: {str(e)}", "red")
    
    def update_capture_preview(self, image_path):
        """Atualiza o preview com a última captura"""
        try:
            from PIL import Image, ImageTk
            
            # Carrega a imagem
            img = Image.open(image_path)
            
            # Obtém tamanho atual do canvas
            canvas_width = self.preview_canvas.winfo_width()
            canvas_height = self.preview_canvas.winfo_height()
            
            # Se o canvas ainda não foi desenhado, usa valores padrão
            if canvas_width <= 1:
                canvas_width = 300
            if canvas_height <= 1:
                canvas_height = 500
            
            # Redimensiona mantendo proporção para caber no preview
            # Deixa margem de 20px de cada lado
            img.thumbnail((canvas_width - 40, canvas_height - 40), Image.Resampling.LANCZOS)
            
            # Converte para PhotoImage
            self.preview_photo = ImageTk.PhotoImage(img)
            
            # Remove texto inicial se existir
            if self.preview_text_id:
                self.preview_canvas.delete(self.preview_text_id)
                self.preview_text_id = None
            
            # Remove imagem anterior se existir
            if self.preview_image_id:
                self.preview_canvas.delete(self.preview_image_id)
            
            # Centraliza a imagem no canvas
            x = canvas_width // 2
            y = canvas_height // 2
            
            self.preview_image_id = self.preview_canvas.create_image(
                x, y,
                image=self.preview_photo,
                anchor=tk.CENTER
            )
            
        except Exception as e:
            print(f"Erro ao atualizar preview: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ScreenCaptureApp(root)
    root.mainloop()