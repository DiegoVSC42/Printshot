import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageGrab, ImageTk, ImageDraw
import json
import os
from datetime import datetime
import pyautogui

class ScreenCaptureApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Captura de Área Fixa - Chrome DevTools")
        self.root.geometry("500x550")
        
        # Arquivo para salvar as coordenadas
        self.config_file = "capture_area.json"
        self.area_coords = self.load_coords()
        
        # Variáveis para seleção de área
        self.selecting = False
        self.selection_window = None
        self.preview_window = None
        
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
            for child in self.adjust_frame.winfo_children():
                if isinstance(child, (ttk.Spinbox, ttk.Button)):
                    child.config(state="disabled")
        
        # Botões principais
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        self.select_btn = ttk.Button(button_frame, text="📐 Selecionar Área", 
                                     command=self.start_selection, width=20)
        self.select_btn.grid(row=0, column=0, padx=5, pady=5)
        
        self.capture_btn = ttk.Button(button_frame, text="📸 Capturar Tela", 
                                      command=self.capture_screen, width=20)
        self.capture_btn.grid(row=1, column=0, padx=5, pady=5)
        
        if not self.area_coords:
            self.capture_btn.config(state="disabled")
        
        # Frame para opções de salvamento
        save_frame = ttk.LabelFrame(main_frame, text="Opções de Salvamento", padding="10")
        save_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        self.save_path_var = tk.StringVar(value=os.path.join(os.getcwd(), "capturas"))
        
        ttk.Label(save_frame, text="Pasta de destino:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(save_frame, textvariable=self.save_path_var, width=35).grid(row=1, column=0, padx=5)
        ttk.Button(save_frame, text="...", command=self.choose_folder, width=3).grid(row=1, column=1)
        
        # Instruções
        instructions = """
Instruções:
1. Clique em "Selecionar Área" e marque a região do DevTools
2. Use os ajustes finos para refinar as coordenadas
3. Clique em "Visualizar Área" para ver o preview
4. Use "Capturar Tela" sempre que precisar tirar print
        """
        ttk.Label(main_frame, text=instructions, justify=tk.LEFT, 
                 foreground="gray").grid(row=5, column=0, columnspan=2, pady=10)
    
    def on_adjust_change(self):
        """Atualiza o preview quando os valores mudam"""
        if self.preview_window and self.preview_window.winfo_exists():
            self.update_preview()
    
    def show_preview(self):
        """Mostra preview da área selecionada"""
        if self.preview_window and self.preview_window.winfo_exists():
            self.preview_window.destroy()
        
        self.preview_window = tk.Toplevel(self.root)
        self.preview_window.title("Preview da Área")
        self.preview_window.attributes('-topmost', True)
        
        # Obtém as coordenadas virtuais da tela
        try:
            import ctypes
            user32 = ctypes.windll.user32
            virtual_width = user32.GetSystemMetrics(78)
            virtual_height = user32.GetSystemMetrics(79)
            virtual_left = user32.GetSystemMetrics(76)
            virtual_top = user32.GetSystemMetrics(77)
        except:
            virtual_width = self.preview_window.winfo_screenwidth()
            virtual_height = self.preview_window.winfo_screenheight()
            virtual_left = 0
            virtual_top = 0
        
        self.preview_window.geometry(f"{virtual_width}x{virtual_height}+{virtual_left}+{virtual_top}")
        self.preview_window.attributes('-alpha', 0.4)
        self.preview_window.configure(background='black')
        self.preview_window.overrideredirect(True)
        
        self.preview_canvas = tk.Canvas(self.preview_window, 
                                       highlightthickness=0, 
                                       background='black')
        self.preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Desenha o retângulo
        self.update_preview()
        
        # Instruções
        self.preview_canvas.create_text(
            virtual_width // 2, 50,
            text="Preview da área de captura\nAjuste os valores na janela principal\nClique aqui para fechar",
            fill="white", font=("Arial", 14, "bold"), tags="text"
        )
        
        self.preview_canvas.bind('<Button-1>', lambda e: self.preview_window.destroy())
        self.preview_window.bind('<Escape>', lambda e: self.preview_window.destroy())
    
    def update_preview(self):
        """Atualiza o retângulo do preview"""
        if not self.preview_window or not self.preview_window.winfo_exists():
            return
        
        self.preview_canvas.delete('rect')
        
        x = self.x_var.get()
        y = self.y_var.get()
        width = self.width_var.get()
        height = self.height_var.get()
        
        # Obtém offset da tela virtual
        try:
            import ctypes
            user32 = ctypes.windll.user32
            virtual_left = user32.GetSystemMetrics(76)
            virtual_top = user32.GetSystemMetrics(77)
        except:
            virtual_left = 0
            virtual_top = 0
        
        # Converte coordenadas absolutas para coordenadas do canvas
        canvas_x = x - virtual_left
        canvas_y = y - virtual_top
        
        # Desenha retângulo vermelho
        self.preview_canvas.create_rectangle(
            canvas_x, canvas_y,
            canvas_x + width, canvas_y + height,
            outline='red', width=4, tags='rect'
        )
        
        # Adiciona label com as dimensões
        self.preview_canvas.create_text(
            canvas_x + width // 2, canvas_y - 20,
            text=f"{width}x{height}px",
            fill="yellow", font=("Arial", 12, "bold"), tags='rect'
        )
    
    def save_adjustments(self):
        """Salva os ajustes feitos"""
        self.area_coords = {
            'x': self.x_var.get(),
            'y': self.y_var.get(),
            'width': self.width_var.get(),
            'height': self.height_var.get()
        }
        self.save_coords(self.area_coords)
        self.update_interface()
        messagebox.showinfo("Sucesso", "Ajustes salvos com sucesso!")
        
        if self.preview_window and self.preview_window.winfo_exists():
            self.preview_window.destroy()
    
    def load_coords(self):
        """Carrega coordenadas salvas"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                return None
        return None
    
    def save_coords(self, coords):
        """Salva coordenadas no arquivo"""
        with open(self.config_file, 'w') as f:
            json.dump(coords, f)
    
    def start_selection(self):
        """Inicia o processo de seleção de área"""
        self.root.iconify()
        self.root.after(500, self.create_selection_window)
    
    def create_selection_window(self):
        """Cria janela transparente para seleção"""
        self.selection_window = tk.Toplevel(self.root)
        
        # Captura as dimensões de todos os monitores
        screen_width = self.selection_window.winfo_screenwidth()
        screen_height = self.selection_window.winfo_screenheight()
        
        # Obtém as coordenadas virtuais da tela (incluindo monitores secundários)
        try:
            import ctypes
            user32 = ctypes.windll.user32
            virtual_width = user32.GetSystemMetrics(78)
            virtual_height = user32.GetSystemMetrics(79)
            virtual_left = user32.GetSystemMetrics(76)
            virtual_top = user32.GetSystemMetrics(77)
            
            self.virtual_offset_x = virtual_left
            self.virtual_offset_y = virtual_top
        except:
            virtual_width = screen_width
            virtual_height = screen_height
            virtual_left = 0
            virtual_top = 0
            self.virtual_offset_x = 0
            self.virtual_offset_y = 0
        
        # Configura a janela para cobrir todos os monitores
        self.selection_window.geometry(f"{virtual_width}x{virtual_height}+{virtual_left}+{virtual_top}")
        self.selection_window.attributes('-topmost', True)
        self.selection_window.attributes('-alpha', 0.3)
        self.selection_window.configure(background='black')
        self.selection_window.overrideredirect(True)
        
        # Canvas para desenhar a seleção
        self.canvas = tk.Canvas(self.selection_window, cursor="cross", 
                               highlightthickness=0, background='black')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Instrução
        instruction_x = (virtual_width // 2) + virtual_left
        self.canvas.create_text(
            instruction_x, 50,
            text="Arraste o mouse para selecionar a área do Chrome DevTools\nPressione ESC para cancelar",
            fill="white", font=("Arial", 16, "bold")
        )
        
        self.start_x = None
        self.start_y = None
        self.rect = None
        
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.selection_window.bind('<Escape>', lambda e: self.cancel_selection())
    
    def on_press(self, event):
        # Ajusta as coordenadas com o offset dos monitores
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.canvas_start_x = event.x
        self.canvas_start_y = event.y
        
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(
            event.x, event.y, event.x, event.y,
            outline='red', width=3
        )
    
    def on_drag(self, event):
        if self.rect:
            self.canvas.coords(self.rect, self.canvas_start_x, self.canvas_start_y, event.x, event.y)
    
    def on_release(self, event):
        end_x_root = event.x_root
        end_y_root = event.y_root
        
        # Calcula coordenadas reais da tela (não do canvas)
        x = min(self.start_x, end_x_root)
        y = min(self.start_y, end_y_root)
        width = abs(end_x_root - self.start_x)
        height = abs(end_y_root - self.start_y)
        
        if width < 10 or height < 10:
            messagebox.showwarning("Área muito pequena", 
                                  "Selecione uma área maior!")
            self.cancel_selection()
            return
        
        # Salva coordenadas
        self.area_coords = {
            'x': x,
            'y': y,
            'width': width,
            'height': height
        }
        self.save_coords(self.area_coords)
        
        # Atualiza as variáveis de ajuste
        self.x_var.set(x)
        self.y_var.set(y)
        self.width_var.set(width)
        self.height_var.set(height)
        
        self.selection_window.destroy()
        self.root.deiconify()
        
        messagebox.showinfo("Sucesso", 
                          f"Área configurada!\n\n"
                          f"Posição: ({x}, {y})\n"
                          f"Tamanho: {width}x{height}px\n\n"
                          f"Use 'Ajuste Fino' para refinar!")
        
        self.update_interface()
    
    def cancel_selection(self):
        if self.selection_window:
            self.selection_window.destroy()
        self.root.deiconify()
    
    def update_interface(self):
        """Atualiza a interface com as novas coordenadas"""
        if self.area_coords:
            coords_text = f"X: {self.area_coords['x']}, Y: {self.area_coords['y']}\n"
            coords_text += f"Largura: {self.area_coords['width']}px, Altura: {self.area_coords['height']}px"
            self.coords_label.config(text=coords_text)
            self.status_label.config(text="✓ Área configurada", foreground="green")
            self.capture_btn.config(state="normal")
            
            # Habilita os controles de ajuste
            for child in self.adjust_frame.winfo_children():
                if isinstance(child, (ttk.Spinbox, ttk.Button, ttk.Frame)):
                    try:
                        child.config(state="normal")
                    except:
                        pass
                elif isinstance(child, ttk.Frame):
                    for subchild in child.winfo_children():
                        try:
                            subchild.config(state="normal")
                        except:
                            pass
    
    def choose_folder(self):
        """Escolhe pasta de destino"""
        folder = filedialog.askdirectory()
        if folder:
            self.save_path_var.set(folder)
    
    def capture_screen(self):
        """Captura a área definida da tela"""
        if not self.area_coords:
            messagebox.showerror("Erro", "Configure a área primeiro!")
            return
        
        # Cria pasta se não existir
        save_path = self.save_path_var.get()
        os.makedirs(save_path, exist_ok=True)
        
        # Captura a tela usando múltiplos métodos
        try:
            x = self.area_coords['x']
            y = self.area_coords['y']
            width = self.area_coords['width']
            height = self.area_coords['height']
            
            # Tenta primeiro com PyAutoGUI (melhor para capturar Chrome)
            try:
                screenshot = pyautogui.screenshot(region=(x, y, width, height))
            except:
                # Fallback para ImageGrab
                screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height), all_screens=True)
            
            # Verifica se a imagem não está preta
            import numpy as np
            img_array = np.array(screenshot)
            if img_array.mean() < 10:  # Imagem muito escura
                # Tenta método alternativo usando mss
                try:
                    import mss
                    with mss.mss() as sct:
                        monitor = {"top": y, "left": x, "width": width, "height": height}
                        sct_img = sct.grab(monitor)
                        screenshot = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                except ImportError:
                    messagebox.showwarning("Aviso", 
                        "Imagem pode estar preta. Instale 'mss' para melhor captura:\n\n"
                        "pip install mss\n\n"
                        "Salvando mesmo assim...")
            
            # Salva com timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"captura_{timestamp}.png"
            filepath = os.path.join(save_path, filename)
            screenshot.save(filepath)
            
            messagebox.showinfo("Sucesso", 
                              f"Captura salva!\n\n{filepath}")
            
            # Opção para abrir a imagem
            if messagebox.askyesno("Abrir imagem", "Deseja visualizar a captura?"):
                os.startfile(filepath)
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao capturar tela:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ScreenCaptureApp(root)
    root.mainloop()