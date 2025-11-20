"""
Módulo Preprocessor para Computador 2.0
Realiza el preprocesamiento del código ensamblador:
- Eliminación de comentarios
- Identificación de etiquetas (labels)
- Construcción de tabla de símbolos
- Procesamiento de directivas (.DATA, .EQU, etc.)
"""

import re


class Preprocessor:
    def __init__(self):
        """Inicializa el preprocesador."""
        self.labels = {}
        self.symbols = {}
        self.constants = {}
        self.data_section = {}
        self.relocation_info = []
        
    def preprocess(self, source_code, start_address=196608):
        """
        Preprocesa el código fuente completo.
        
        Args:
            source_code (str): Código fuente ensamblador
            start_address (int): Dirección de inicio (default: CODE_START)
            
        Returns:
            dict: {
                'lines': lista de líneas limpias,
                'labels': diccionario de etiquetas -> dirección,
                'symbols': tabla de símbolos completa,
                'constants': constantes definidas,
                'data': datos definidos,
                'relocations': información de relocalización
            }
        """
        # Fase 1: Limpiar código (quitar comentarios, espacios)
        clean_lines = self._clean_source(source_code)
        
        # Fase 2: Primera pasada - identificar labels y símbolos
        processed_lines = self._first_pass(clean_lines, start_address)
        
        return {
            'lines': processed_lines,
            'labels': self.labels,
            'symbols': self.symbols,
            'constants': self.constants,
            'data': self.data_section,
            'relocations': self.relocation_info,
            'start_address': start_address
        }
    
    def _clean_source(self, source_code):
        """
        Limpia el código fuente: elimina comentarios y líneas vacías.
        
        Args:
            source_code (str): Código fuente
            
        Returns:
            list: Lista de líneas limpias
        """
        lines = []
        for line in source_code.split('\n'):
            # Eliminar comentarios (después de ';' o '//')
            line = re.sub(r';.*$', '', line)
            line = re.sub(r'//.*$', '', line)
            
            # Eliminar espacios extra al inicio/final
            line = line.strip()
            
            if line:
                lines.append(line)
        
        return lines
    
    def _first_pass(self, lines, start_address):
        """
        Primera pasada: identifica etiquetas, directivas y construye tabla de símbolos.
        
        Args:
            lines (list): Líneas de código limpias
            start_address (int): Dirección de inicio
            
        Returns:
            list: Lista de líneas procesadas (sin etiquetas separadas)
        """
        address = start_address
        processed_lines = []
        
        for line_num, line in enumerate(lines):
            original_line = line
            
            # Detectar etiquetas (terminan en ':')
            if ':' in line:
                parts = line.split(':', 1)
                label = parts[0].strip()
                
                # Guardar etiqueta con su dirección
                self.labels[label] = address
                self.symbols[label] = {
                    'address': address,
                    'type': 'label',
                    'line': line_num + 1
                }
                
                # Si hay instrucción después de la etiqueta
                if len(parts) > 1 and parts[1].strip():
                    line = parts[1].strip()
                    processed_lines.append(line)
                    address += 1
                continue
            
            # Directiva .DATA (datos en memoria)
            elif line.upper().startswith('.DATA'):
                # Formato: .DATA nombre valor
                parts = line.split(maxsplit=2)
                if len(parts) >= 3:
                    name = parts[1]
                    value_str = parts[2]
                    value = self._parse_immediate(value_str)
                    
                    self.data_section[name] = {
                        'address': address,
                        'value': value,
                        'line': line_num + 1
                    }
                    self.symbols[name] = {
                        'address': address,
                        'type': 'data',
                        'value': value,
                        'line': line_num + 1
                    }
                    address += 1
                continue
            
            # Directiva .EQU (constantes)
            elif line.upper().startswith('.EQU'):
                # Formato: .EQU nombre valor
                parts = line.split(maxsplit=2)
                if len(parts) >= 3:
                    name = parts[1]
                    value_str = parts[2]
                    value = self._parse_immediate(value_str)
                    
                    self.constants[name] = value
                    self.symbols[name] = {
                        'type': 'constant',
                        'value': value,
                        'line': line_num + 1
                    }
                continue
            
            # Directiva .EXTERN (símbolo externo)
            elif line.upper().startswith('.EXTERN'):
                parts = line.split()
                if len(parts) >= 2:
                    name = parts[1]
                    self.symbols[name] = {
                        'type': 'extern',
                        'line': line_num + 1
                    }
                    self.relocation_info.append({
                        'symbol': name,
                        'type': 'extern'
                    })
                continue
            
            # Directiva .GLOBAL (símbolo global/exportado)
            elif line.upper().startswith('.GLOBAL'):
                parts = line.split()
                if len(parts) >= 2:
                    name = parts[1]
                    if name in self.symbols:
                        self.symbols[name]['global'] = True
                continue
            
            # Instrucciones normales (no directivas)
            elif not line.startswith('.'):
                processed_lines.append(line)
                address += 1
        
        return processed_lines
    
    def _parse_immediate(self, value_str):
        """
        Parsea un valor inmediato (decimal, hexadecimal, binario).
        
        Args:
            value_str (str): String del valor
            
        Returns:
            int: Valor parseado
        """
        value_str = value_str.strip().upper()
        
        # Hexadecimal (0x...)
        if value_str.startswith('0X'):
            return int(value_str, 16)
        
        # Binario (0b...)
        elif value_str.startswith('0B'):
            return int(value_str, 2)
        
        # Decimal (default)
        else:
            try:
                return int(value_str)
            except ValueError:
                # Podría ser una referencia a constante
                if value_str in self.constants:
                    return self.constants[value_str]
                raise ValueError(f"Valor inmediato inválido: {value_str}")
    
    def resolve_symbol(self, name):
        """
        Resuelve un símbolo a su dirección o valor.
        
        Args:
            name (str): Nombre del símbolo
            
        Returns:
            int: Dirección o valor del símbolo
        """
        if name in self.labels:
            return self.labels[name]
        elif name in self.constants:
            return self.constants[name]
        elif name in self.symbols:
            symbol = self.symbols[name]
            if 'address' in symbol:
                return symbol['address']
            elif 'value' in symbol:
                return symbol['value']
        
        raise ValueError(f"Símbolo no definido: {name}")
    
    def get_symbol_table(self):
        """
        Retorna la tabla de símbolos completa.
        
        Returns:
            dict: Tabla de símbolos
        """
        return self.symbols.copy()
    
    def get_labels(self):
        """
        Retorna el diccionario de etiquetas.
        
        Returns:
            dict: Etiquetas -> direcciones
        """
        return self.labels.copy()
    
    def get_relocation_info(self):
        """
        Retorna la información de relocalización.
        
        Returns:
            list: Lista de entradas de relocalización
        """
        return self.relocation_info.copy()
    
    def reset(self):
        """Reinicia el estado del preprocesador."""
        self.labels = {}
        self.symbols = {}
        self.constants = {}
        self.data_section = {}
        self.relocation_info = []
