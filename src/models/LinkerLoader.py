"""
Módulo Enlazador-Cargador para Computador 2.0
Maneja código relocalizable, símbolos externos y enlazado de módulos
"""

import json
from pathlib import Path


class LinkerLoader:
    def __init__(self):
        """Inicializa el enlazador-cargador."""
        self.modules = []
        self.global_symbol_table = {}
        self.relocation_info = []
        self.linked_code = []
        self.base_address = 196608  # CODE_START por defecto
    
    def add_module(self, module_data):
        """
        Añade un módulo para enlazar.
        
        Args:
            module_data (dict): Datos del módulo con 'binary', 'symbols', 'relocations'
        """
        self.modules.append(module_data)
    
    def load_module_from_file(self, filepath):
        """
        Carga un módulo desde un archivo.
        
        Args:
            filepath (str): Ruta al archivo del módulo
            
        Returns:
            dict: Datos del módulo
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Intentar parsear como JSON (formato con metadatos)
        try:
            module_data = json.loads(content)
            self.add_module(module_data)
            return module_data
        except json.JSONDecodeError:
            # Si no es JSON, asumir que es código binario puro
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            module_data = {
                'binary': lines,
                'symbols': {},
                'relocations': [],
                'name': Path(filepath).stem
            }
            self.add_module(module_data)
            return module_data
    
    def link(self, base_address=None):
        """
        Enlaza todos los módulos cargados.
        
        Args:
            base_address (int, optional): Dirección base para el código enlazado
            
        Returns:
            dict: Código enlazado y tabla de símbolos
        """
        if base_address is not None:
            self.base_address = base_address
        
        # Primera pasada: construir tabla global de símbolos
        current_address = self.base_address
        
        for module in self.modules:
            module['base_address'] = current_address
            
            # Agregar símbolos del módulo a la tabla global
            for symbol_name, symbol_info in module.get('symbols', {}).items():
                if symbol_info.get('type') == 'label':
                    # Calcular dirección absoluta del símbolo
                    relative_addr = symbol_info['address']
                    absolute_addr = current_address + (relative_addr - module.get('start_address', 196608))
                    
                    if symbol_name in self.global_symbol_table:
                        raise LinkerError(f"Símbolo duplicado: {symbol_name}")
                    
                    self.global_symbol_table[symbol_name] = {
                        'address': absolute_addr,
                        'module': module.get('name', 'unknown')
                    }
            
            # Avanzar dirección base
            current_address += len(module['binary'])
        
        # Segunda pasada: relocalizar código
        self.linked_code = []
        
        for module in self.modules:
            base = module['base_address']
            
            for i, instruction in enumerate(module['binary']):
                # Verificar si esta instrucción necesita relocalización
                relocated_instr = self._relocate_instruction(
                    instruction,
                    module.get('relocations', []),
                    i,
                    base
                )
                self.linked_code.append(relocated_instr)
        
        return {
            'binary': self.linked_code,
            'symbols': self.global_symbol_table,
            'base_address': self.base_address,
            'total_size': len(self.linked_code)
        }
    
    def _relocate_instruction(self, instruction, relocations, index, base_address):
        """
        Relocaliza una instrucción si es necesario.
        
        Args:
            instruction (str): Instrucción binaria de 64 bits
            relocations (list): Lista de información de relocalización
            index (int): Índice de la instrucción en el módulo
            base_address (int): Dirección base del módulo
            
        Returns:
            str: Instrucción relocalizada
        """
        # Buscar si esta instrucción necesita relocalización
        for reloc in relocations:
            if reloc.get('offset') == index:
                symbol_name = reloc.get('symbol')
                reloc_type = reloc.get('type', 'absolute')
                
                if symbol_name in self.global_symbol_table:
                    target_address = self.global_symbol_table[symbol_name]['address']
                    
                    # Modificar la instrucción según el tipo de relocalización
                    if reloc_type == 'absolute':
                        # Reemplazar campo de dirección con dirección absoluta
                        instruction = self._patch_address(instruction, target_address)
                    
                    elif reloc_type == 'relative':
                        # Calcular desplazamiento relativo
                        current_address = base_address + index
                        offset = target_address - current_address
                        instruction = self._patch_address(instruction, offset)
                else:
                    raise LinkerError(f"Símbolo no definido: {symbol_name}")
        
        return instruction
    
    def _patch_address(self, instruction, address):
        """
        Modifica el campo de dirección de una instrucción.
        
        Args:
            instruction (str): Instrucción binaria de 64 bits
            address (int): Nueva dirección
            
        Returns:
            str: Instrucción modificada
        """
        # Detectar tipo de instrucción para saber dónde está el campo de dirección
        # Esto depende del formato de instrucción
        
        # Para simplificar, asumimos que las direcciones están en los últimos 24 bits
        # para instrucciones de formato J e I
        
        # Extraer opcode (primeros bits)
        if len(instruction) == 64:
            # Instrucción de formato J (40 bits opcode + 24 bits dirección)
            # o formato I (35 bits opcode + 5 bits reg + 24 bits dirección)
            
            # Intentar detectar formato J (opcode de 40 bits)
            if instruction[:40] in self._get_j_format_opcodes():
                opcode = instruction[:40]
                addr_field = format(address & 0xFFFFFF, '024b')
                return opcode + addr_field
            
            # Intentar detectar formato I (opcode de 35 bits)
            elif instruction[:35] in self._get_i_format_opcodes():
                opcode_and_reg = instruction[:40]  # 35 bits opcode + 5 bits reg
                addr_field = format(address & 0xFFFFFF, '024b')
                return opcode_and_reg + addr_field
        
        # Si no se puede parchear, retornar sin cambios
        return instruction
    
    def _get_j_format_opcodes(self):
        """Obtiene la lista de opcodes de formato J."""
        try:
            base_path = Path(__file__).parent.parent.parent
            opcodes_path = base_path / "opcodes.json"
            with open(opcodes_path, 'r', encoding='utf-8') as f:
                opcodes = json.load(f)
            return opcodes.get('40', [])
        except Exception:
            return []
    
    def _get_i_format_opcodes(self):
        """Obtiene la lista de opcodes de formato I."""
        try:
            base_path = Path(__file__).parent.parent.parent
            opcodes_path = base_path / "opcodes.json"
            with open(opcodes_path, 'r', encoding='utf-8') as f:
                opcodes = json.load(f)
            return opcodes.get('35', [])
        except Exception:
            return []
    
    def load_to_memory(self, vm, base_address=None):
        """
        Carga el código enlazado en la memoria de una máquina virtual.
        
        Args:
            vm (VirtualMachine): Instancia de la máquina virtual
            base_address (int, optional): Dirección base de carga
        """
        if not self.linked_code:
            raise LinkerError("No hay código enlazado. Ejecute link() primero.")
        
        if base_address is None:
            base_address = self.base_address
        
        vm.load_program(self.linked_code, base_address)
    
    def save_linked_code(self, output_path):
        """
        Guarda el código enlazado en un archivo.
        
        Args:
            output_path (str): Ruta del archivo de salida
        """
        if not self.linked_code:
            raise LinkerError("No hay código enlazado. Ejecute link() primero.")
        
        output_data = {
            'binary': self.linked_code,
            'symbols': self.global_symbol_table,
            'base_address': self.base_address,
            'format': 'linked_executable'
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2)
    
    def save_binary_only(self, output_path):
        """
        Guarda solo el código binario (sin metadatos) en un archivo.
        
        Args:
            output_path (str): Ruta del archivo de salida
        """
        if not self.linked_code:
            raise LinkerError("No hay código enlazado. Ejecute link() primero.")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for instruction in self.linked_code:
                f.write(instruction + '\n')
    
    def reset(self):
        """Reinicia el enlazador-cargador."""
        self.modules = []
        self.global_symbol_table = {}
        self.relocation_info = []
        self.linked_code = []
    
    def print_symbol_table(self):
        """Imprime la tabla de símbolos globales."""
        print("=" * 60)
        print("TABLA DE SÍMBOLOS GLOBALES")
        print("=" * 60)
        print(f"{'Símbolo':<20} {'Dirección':<12} {'Módulo':<20}")
        print("-" * 60)
        
        for symbol, info in sorted(self.global_symbol_table.items()):
            addr = info['address']
            module = info.get('module', 'unknown')
            print(f"{symbol:<20} 0x{addr:08X}    {module:<20}")
        
        print("=" * 60)
    
    def get_symbol_address(self, symbol_name):
        """
        Obtiene la dirección de un símbolo.
        
        Args:
            symbol_name (str): Nombre del símbolo
            
        Returns:
            int: Dirección del símbolo
        """
        if symbol_name in self.global_symbol_table:
            return self.global_symbol_table[symbol_name]['address']
        raise LinkerError(f"Símbolo no encontrado: {symbol_name}")


class LinkerError(Exception):
    """Excepción para errores del enlazador."""
    pass


def link_files(file_paths, output_path=None, base_address=196608):
    """
    Función de conveniencia para enlazar múltiples archivos.
    
    Args:
        file_paths (list): Lista de rutas de archivos a enlazar
        output_path (str, optional): Ruta del archivo de salida
        base_address (int): Dirección base de carga
        
    Returns:
        dict: Resultado del enlazado
    """
    linker = LinkerLoader()
    
    for filepath in file_paths:
        linker.load_module_from_file(filepath)
    
    result = linker.link(base_address)
    
    if output_path:
        linker.save_binary_only(output_path)
    
    return result


def create_relocatable_module(binary_code, symbols, relocations, name='module'):
    """
    Crea un módulo relocalizable a partir de código binario y símbolos.
    
    Args:
        binary_code (list): Lista de instrucciones binarias
        symbols (dict): Tabla de símbolos
        relocations (list): Información de relocalización
        name (str): Nombre del módulo
        
    Returns:
        dict: Módulo relocalizable
    """
    return {
        'binary': binary_code,
        'symbols': symbols,
        'relocations': relocations,
        'name': name,
        'format': 'relocatable_module'
    }


def save_relocatable_module(module_data, output_path):
    """
    Guarda un módulo relocalizable en un archivo.
    
    Args:
        module_data (dict): Datos del módulo
        output_path (str): Ruta del archivo de salida
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(module_data, f, indent=2)
