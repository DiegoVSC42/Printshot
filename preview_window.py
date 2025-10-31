"""
Janela de preview da área de captura
"""
import tkinter as tk

class PreviewWindow:
    def __init__(self):
        self.window = None
        self.canvas = None
        
    def show(self, x, y, width, height):
        """
        Mostra o preview da área
        
        Args:
            x, y: coordenadas do canto superior esquerdo
            width, height: dimensões da área
        """
        if self.window and self.window.winfo_exists():
            self.update(x, y, width, height)
            return
        
        self.window = tk.Toplevel()
        self.window.title("Preview da Área")
        self.window.attributes('-topmost', True)
        
        # Obtém as coordenadas virtuais da tela
        try:
            import ctypes
            user32 = ctypes.windll.user32
            virtual_width = user32.GetSystemMetrics(78)
            virtual_height = user32.GetSystemMetrics(79)
            virtual_left = user32.GetSystemMetrics(76)
            virtual_top = user32.GetSystemMetrics(77)
        except:
            virtual_width = self.window.winfo_screenwidth()
            virtual_height = self.window.winfo_screenheight()
            virtual_left = 0
            virtual_top = 0
        
        self.virtual_left = virtual_left
        self.virtual_top = virtual_top
        
        self.window.geometry(f"{virtual_width}x{virtual_height}+{virtual_left}+{virtual_top}")
        self.window.attributes('-alpha', 0.4)
        self.window.configure(background='black')
        self.window.overrideredirect(True)
        
        self.canvas = tk.Canvas(self.window, 
                               highlightthickness=0, 
                               background='black')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Instruções
        self.canvas.create_text(
            virtual_width // 2, 50,
            text="Preview da área de captura\nAjuste os valores na janela principal\nClique aqui ou pressione ESC para fechar",
            fill="white", font=("Arial", 14, "bold"), tags="text"
        )
        
        # Eventos
        self.canvas.bind('<Button-1>', lambda e: self.close())
        self.window.bind('<Escape>', lambda e: self.close())
        
        # Desenha o retângulo inicial
        self.update(x, y, width, height)
    
    def update(self, x, y, width, height):
        """Atualiza o retângulo do preview"""
        if not self.window or not self.window.winfo_exists():
            return
        
        self.canvas.delete('rect')
        
        # Converte coordenadas absolutas para coordenadas do canvas
        canvas_x = x - self.virtual_left
        canvas_y = y - self.virtual_top
        
        # Desenha retângulo vermelho
        self.canvas.create_rectangle(
            canvas_x, canvas_y,
            canvas_x + width, canvas_y + height,
            outline='red', width=4, tags='rect'
        )
        
        # Adiciona label com as dimensões
        self.canvas.create_text(
            canvas_x + width // 2, canvas_y - 20,
            text=f"{width}x{height}px",
            fill="yellow", font=("Arial", 12, "bold"), tags='rect'
        )
    
    def close(self):
        """Fecha a janela de preview"""
        if self.window and self.window.winfo_exists():
            self.window.destroy()
    
    def is_open(self):
        """Verifica se a janela está aberta"""
        return self.window and self.window.winfo_exists()