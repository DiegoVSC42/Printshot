"""
Gerenciador de configurações da aplicação
"""
import json
import os

class ConfigManager:
    def __init__(self, config_file="capture_area.json"):
        self.config_file = config_file
    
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
            json.dump(coords, f, indent=4)
    
    def coords_exist(self):
        """Verifica se existem coordenadas salvas"""
        return os.path.exists(self.config_file)