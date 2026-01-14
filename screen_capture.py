"""
Módulo responsável pela captura de tela
"""
from PIL import Image, ImageGrab
import pyautogui
import os
from datetime import datetime

class ScreenCapture:
    @staticmethod
    def capture_area(x, y, width, height, save_path, file_name=None):
        """
        Captura uma área específica da tela
        
        Args:
            x, y: coordenadas do canto superior esquerdo
            width, height: dimensões da área
            save_path: caminho para salvar a imagem
            file_name: nome opcional para o arquivo (se None, usa timestamp)
            
        Returns:
            filepath: caminho completo do arquivo salvo
        """
        # Cria pasta se não existir
        os.makedirs(save_path, exist_ok=True)
        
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
                # Continua com a imagem capturada mesmo se estiver escura
                pass
        
        # Define o nome do arquivo
        if file_name and file_name.strip():
            filename = file_name.strip()
            if not filename.lower().endswith('.png'):
                filename += '.png'
        else:
            # Salva com timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"captura_{timestamp}.png"
            
        filepath = os.path.join(save_path, filename)
        screenshot.save(filepath)
        
        return filepath