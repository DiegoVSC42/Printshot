"""
Módulo para seleção de área na tela
"""
import tkinter as tk

class AreaSelector:
    def __init__(self, callback):
        """
        Args:
            callback: função a ser chamada com as coordenadas (x, y, width, height)
        """
        self.callback = callback
        self.selection_window = None
        self.start_x = None
        self.start_y = None
        self.rect = None
        
    def start_selection(self):
        """Inicia o processo de seleção"""
        self.create_selection_window()
    
    def create_selection_window(self):
        """Cria janela transparente para seleção"""
        self.selection_window = tk.Toplevel()
        
        # Obtém as coordenadas virtuais da tela (incluindo monitores secundários)
        try:
            import ctypes
            user32 = ctypes.windll.user32
            virtual_width = user32.GetSystemMetrics(78)
            virtual_height = user32.GetSystemMetrics(79)
            virtual_left = user32.GetSystemMetrics(76)
            virtual_top = user32.GetSystemMetrics(77)
        except:
            virtual_width = self.selection_window.winfo_screenwidth()
            virtual_height = self.selection_window.winfo_screenheight()
            virtual_left = 0
            virtual_top = 0
        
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
            text="Arraste o mouse para selecionar a área\nPressione ESC para cancelar",
            fill="white", font=("Arial", 16, "bold")
        )
        
        # Bind eventos
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.selection_window.bind('<Escape>', lambda e: self.cancel_selection())
    
    def on_press(self, event):
        """Início do arrasto"""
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
        """Durante o arrasto"""
        if self.rect:
            self.canvas.coords(self.rect, self.canvas_start_x, self.canvas_start_y, 
                             event.x, event.y)
    
    def on_release(self, event):
        """Fim do arrasto"""
        end_x_root = event.x_root
        end_y_root = event.y_root
        
        # Calcula coordenadas reais da tela
        x = min(self.start_x, end_x_root)
        y = min(self.start_y, end_y_root)
        width = abs(end_x_root - self.start_x)
        height = abs(end_y_root - self.start_y)
        
        self.selection_window.destroy()
        
        # Chama o callback com as coordenadas
        if width > 10 and height > 10:
            self.callback(x, y, width, height)
        else:
            self.callback(None, None, None, None)  # Área muito pequena
    
    def cancel_selection(self):
        """Cancela a seleção"""
        if self.selection_window:
            self.selection_window.destroy()
        self.callback(None, None, None, None)