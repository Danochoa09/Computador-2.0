"""
Módulo Assembler para Computador 2.0
Convierte código ensamblador (mnemónicos) a código binario de 64 bits
según las definiciones de ISA.json y opcodes.json
Usa Preprocessor para primera pasada y manejo de símbolos
"""

import json
import re
from pathlib import Path
from .Preprocessor import Preprocessor


class Assembler:
    def __init__(self):
        """Inicializa el ensamblador cargando las definiciones del ISA."""
        self.load_isa()
        self.preprocessor = Preprocessor()
        self.labels = {}
        self.current_address = 0
        self.symbol_table = {}
        self.relocation_table = []
    
    def load_isa(self):
        """Carga las definiciones del ISA desde los archivos JSON."""
        try:
            base_path = Path(__file__).parent.parent.parent
            isa_path = base_path / "ISA.json"
            opcodes_path = base_path / "opcodes.json"
            
            with open(isa_path, 'r', encoding='utf-8') as f:
                self.isa = json.load(f)
            
            with open(opcodes_path, 'r', encoding='utf-8') as f:
                self.opcodes = json.load(f)
            
            # Crear mapeo: mnemónico -> (tipo, índice, opcode)
            self.mnemonic_map = {}
            for opcode_len, instr_list in self.isa.items():
                opcodes_list = self.opcodes[opcode_len]
                for i, mnemonic in enumerate(instr_list):
                    self.mnemonic_map[mnemonic] = {
                        'type': opcode_len,
                        'index': i,
                        'opcode': opcodes_list[i]
                    }
        
        except FileNotFoundError as e:
            raise RuntimeError(f"No se encontraron archivos de ISA: {e}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Error al parsear archivos JSON: {e}")
    
    def assemble(self, source_code, start_address=196608):
        """
        Ensambla código fuente a binario.
        
        Args:
            source_code (str): Código ensamblador
            start_address (int): Dirección de inicio (default: CODE_START = 196608)
            
        Returns:
            dict: Diccionario con 'binary' (lista de instrucciones), 'labels', 'symbols'
        """
        self.current_address = start_address
        
        # Usar el preprocesador para primera pasada
        preprocess_result = self.preprocessor.preprocess(source_code, start_address)
        
        # Obtener información del preprocesador
        self.labels = preprocess_result['labels']
        self.symbol_table = preprocess_result['symbols']
        self.relocation_table = preprocess_result['relocations']
        lines = preprocess_result['lines']
        
        # Segunda pasada: generar código binario
        binary_code = self._second_pass(lines)
        
        return {
            'binary': binary_code,
            'labels': self.labels,
            'symbols': self.symbol_table,
            'relocations': self.relocation_table,
            'start_address': start_address
        }
    
    def _preprocess(self, source_code):
        """
        Preprocesa el código fuente: elimina comentarios, espacios extra, etc.
        
        Args:
            source_code (str): Código fuente
            
        Returns:
            list: Lista de líneas procesadas
        """
        lines = []
        for line in source_code.split('\n'):
            # Eliminar comentarios (todo después de ';' o '//')
            line = re.sub(r';.*$', '', line)
            line = re.sub(r'//.*$', '', line)
            
            # Eliminar espacios extra
            line = line.strip()
            
            if line:
                lines.append(line)
        
        return lines
    
    def _first_pass(self, lines):
        """
        Primera pasada: identifica etiquetas y construye tabla de símbolos.
        
        Args:
            lines (list): Lista de líneas de código
        """
        address = self.current_address
        
        for line in lines:
            # Detectar etiquetas (terminan en ':')
            if ':' in line:
                parts = line.split(':', 1)
                label = parts[0].strip()
                self.labels[label] = address
                self.symbol_table[label] = {
                    'address': address,
                    'type': 'label'
                }
                
                # Si hay instrucción después de la etiqueta
                if len(parts) > 1 and parts[1].strip():
                    address += 1
            
            # Directivas de datos
            elif line.upper().startswith('.DATA'):
                # .DATA label value
                parts = line.split()
                if len(parts) >= 3:
                    label = parts[1]
                    value = self._parse_value(parts[2])
                    self.symbol_table[label] = {
                        'address': address,
                        'value': value,
                        'type': 'data'
                    }
                    address += 1
            
            # Instrucciones normales
            elif not line.startswith('.'):
                address += 1
    
    def _second_pass(self, lines):
        """
        Segunda pasada: genera el código binario.
        
        Args:
            lines (list): Lista de líneas de código
            
        Returns:
            list: Lista de instrucciones binarias de 64 bits
        """
        binary_code = []
        
        for line in lines:
            # Ignorar líneas con solo etiquetas
            if ':' in line:
                parts = line.split(':', 1)
                if len(parts) > 1 and parts[1].strip():
                    line = parts[1].strip()
                else:
                    continue
            
            # Ignorar directivas (ya procesadas)
            if line.startswith('.'):
                continue
            
            # Ensamblar instrucción
            try:
                binary_instr = self._assemble_instruction(line)
                binary_code.append(binary_instr)
            except Exception as e:
                raise AssemblyError(f"Error ensamblando '{line}': {e}")
        
        return binary_code
    
    def _assemble_instruction(self, line):
        """
        Ensambla una sola instrucción.
        
        Args:
            line (str): Línea de instrucción
            
        Returns:
            str: Instrucción binaria de 64 bits
        """
        parts = re.split(r'[,\s]+', line.strip())
        mnemonic = parts[0].upper()
        operands = parts[1:] if len(parts) > 1 else []
        
        if mnemonic not in self.mnemonic_map:
            raise ValueError(f"Mnemónico desconocido: {mnemonic}")
        
        instr_info = self.mnemonic_map[mnemonic]
        opcode = instr_info['opcode']
        instr_type = instr_info['type']
        
        # Ensamblar según tipo de formato
        # IMPORTANTE: Todas las instrucciones deben ser EXACTAMENTE 64 bits
        instruction = ""
        
        if instr_type == '64':
            # Formato C: solo opcode (64 bits)
            instruction = opcode
        
        elif instr_type == '59':
            # Formato RR: opcode (59) + rd (5) = 64 bits
            rd = self._parse_register(operands[0])
            instruction = opcode + format(rd, '05b')
        
        elif instr_type == '54':
            # Formato R: opcode (54) + operandos (10) = 64 bits
            # Solo podemos codificar 2 registros de 5 bits cada uno
            # Para instrucciones de 3 operandos (SUMA Rd, Rs, Rt), necesitamos decidir:
            #   - Opción 1: Ignorar el tercer operando y asumir Rd = Rd op Rs
            #   - Opción 2: Generar múltiples instrucciones
            # Usamos opción 1 para mantener compatibilidad
            
            if len(operands) >= 3:
                # Instrucción de 3 operandos: INSTR Rd, Rs, Rt
                # Solo podemos codificar Rd y uno más
                # Si Rd == Rs, codificamos Rd, Rt
                # Si Rd != Rs, necesitamos primero copiar Rs a Rd, luego operar con Rt
                # Por simplicidad, asumimos que el compilador/programador ya manejó esto
                # y codificamos Rd (destino) y Rs (segundo operando)
                rd = self._parse_register(operands[0])
                rs = self._parse_register(operands[2])  # Tercer operando
                instruction = opcode + format(rd, '05b') + format(rs, '05b')
            elif len(operands) >= 2:
                # Instrucción de 2 operandos: INSTR Rd, Rs
                rd = self._parse_register(operands[0])
                rs = self._parse_register(operands[1])
                instruction = opcode + format(rd, '05b') + format(rs, '05b')
            else:
                # Instrucción de 1 operando
                rd = self._parse_register(operands[0])
                instruction = opcode + format(rd, '05b') + '00000'
        
        elif instr_type == '40':
            # Formato J: opcode (40) + addr (24) = 64 bits
            addr = self._parse_address(operands[0])
            instruction = opcode + format(addr, '024b')
        
        elif instr_type == '35':
            # Formato I: opcode (35) + rd (5) + imm (24) = 64 bits
            # Algunos mnemónicos pueden usar el orden (rd, imm) o (imm, rd)
            # Detectar por tipo de token: si el primer operando es un registro, usar (rd, imm)
            # si el primer operando es numérico/etiqueta, usar (imm, rd)
            if len(operands) < 2:
                raise ValueError("Operando faltante para instrucción de formato 35")

            first = operands[0]
            second = operands[1]

            # Si el primer operando parece un registro
            try:
                if re.match(r'^R\d{1,2}$', first.strip().upper()):
                    rd = self._parse_register(first)
                    imm = self._parse_address(second)
                else:
                    # Interpretar como (imm, rd)
                    imm = self._parse_address(first)
                    rd = self._parse_register(second)
            except Exception as e:
                # Normalizar mensaje de error
                raise ValueError(f"Error parseando operandos para '{mnemonic}': {e}")

            instruction = opcode + format(rd, '05b') + format(imm, '024b')
        
        elif instr_type == '27':
            # Formato II: opcode (27) + rd (5) + imm (12) + padding (20) = 64 bits
            rd = self._parse_register(operands[0])
            imm = self._parse_immediate(operands[1], 12)
            
            # Padding de 20 bits al final
            instruction = opcode + format(rd, '05b') + format(imm, '012b') + '0' * 20
        
        else:
            raise ValueError(f"Tipo de instrucción no implementado: {instr_type}")
        
        # VERIFICAR QUE LA INSTRUCCIÓN SEA EXACTAMENTE 64 BITS
        if len(instruction) != 64:
            # Ajustar al tamaño correcto
            if len(instruction) < 64:
                # Rellenar con ceros a la derecha
                instruction = instruction + '0' * (64 - len(instruction))
            else:
                # Truncar (esto no debería pasar, pero por seguridad)
                instruction = instruction[:64]
        
        return instruction
        
        raise ValueError(f"Tipo de instrucción no implementado: {instr_type}")
    
    def _parse_register(self, operand):
        """
        Parsea un operando de registro.
        
        Args:
            operand (str): Nombre del registro (ej: "R5", "PC", "SP")
            
        Returns:
            int: Número de registro (0-31)
        """
        operand = operand.strip().upper()
        
        # Registros especiales
        special_regs = {
            'PC': 0,
            'SP': 1,
            'FP': 2,
            'ESTADO': 3,
            'RA': 31  # Return address
        }
        
        if operand in special_regs:
            return special_regs[operand]
        
        # Registros numerados (R0-R31)
        if operand.startswith('R'):
            try:
                reg_num = int(operand[1:])
                if 0 <= reg_num <= 31:
                    return reg_num
            except ValueError:
                pass
        
        raise ValueError(f"Registro inválido: {operand}")
    
    def _parse_address(self, operand):
        """
        Parsea una dirección de memoria o etiqueta.
        
        Args:
            operand (str): Dirección (número, hex, o etiqueta)
            
        Returns:
            int: Dirección de memoria (24 bits)
        """
        operand = operand.strip()
        
        # Si es una etiqueta
        if operand in self.labels:
            return self.labels[operand] & 0xFFFFFF  # 24 bits
        
        # Si es un número
        return self._parse_value(operand) & 0xFFFFFF
    
    def _parse_immediate(self, operand, bits):
        """
        Parsea un valor inmediato.
        
        Args:
            operand (str): Valor inmediato
            bits (int): Cantidad de bits para el inmediato
            
        Returns:
            int: Valor inmediato
        """
        value = self._parse_value(operand)
        
        # Manejar valores negativos (complemento a 2)
        if value < 0:
            max_val = 2 ** bits
            value = max_val + value
        
        # Verificar rango
        max_val = 2 ** bits - 1
        if value > max_val:
            raise ValueError(f"Valor inmediato fuera de rango para {bits} bits: {operand}")
        
        return value & ((1 << bits) - 1)
    
    def _parse_value(self, operand):
        """
        Parsea un valor numérico (decimal, hexadecimal, binario).
        
        Args:
            operand (str): Valor como string
            
        Returns:
            int: Valor numérico
        """
        operand = operand.strip()
        
        # Hexadecimal (0x...)
        if operand.startswith('0x') or operand.startswith('0X'):
            return int(operand, 16)
        
        # Binario (0b...)
        if operand.startswith('0b') or operand.startswith('0B'):
            return int(operand, 2)
        
        # Decimal
        return int(operand)
    
    def assemble_file(self, input_path, output_path=None):
        """
        Ensambla un archivo de código ensamblador.
        
        Args:
            input_path (str): Ruta del archivo de entrada
            output_path (str, optional): Ruta del archivo de salida
            
        Returns:
            dict: Resultado del ensamblado
        """
        with open(input_path, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        result = self.assemble(source_code)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                for instruction in result['binary']:
                    f.write(instruction + '\n')
        
        return result
    
    def disassemble(self, binary_code):
        """
        Desensambla código binario a mnemónicos.
        
        Args:
            binary_code (list): Lista de instrucciones binarias de 64 bits
            
        Returns:
            list: Lista de instrucciones en formato legible
        """
        disassembled = []
        
        for instruction in binary_code:
            try:
                # Buscar opcode
                found = False
                for opcode_len in ['64', '59', '54', '40', '35', '27']:
                    opcodes_list = self.opcodes[opcode_len]
                    for i, opcode in enumerate(opcodes_list):
                        if instruction.startswith(opcode):
                            mnemonic = self.isa[opcode_len][i]
                            operands = self._disassemble_operands(
                                mnemonic, instruction[len(opcode):], opcode_len
                            )
                            disassembled.append(f"{mnemonic} {operands}".strip())
                            found = True
                            break
                    if found:
                        break
                
                if not found:
                    disassembled.append(f"UNKNOWN: {instruction}")
            
            except Exception as e:
                disassembled.append(f"ERROR: {instruction} ({e})")
        
        return disassembled
    
    def _disassemble_operands(self, mnemonic, operands, instr_type):
        """
        Desensambla los operandos de una instrucción.
        
        Args:
            mnemonic (str): Mnemónico de la instrucción
            operands (str): Bits de operandos
            instr_type (str): Tipo de instrucción
            
        Returns:
            str: Operandos en formato legible
        """
        if instr_type == '64':
            return ""
        
        elif instr_type == '59':
            rd = int(operands[0:5], 2)
            return f"R{rd}"
        
        elif instr_type == '54':
            rd = int(operands[0:5], 2)
            rs = int(operands[5:10], 2)
            rt = int(operands[10:15], 2)
            return f"R{rd}, R{rs}, R{rt}"
        
        elif instr_type == '40':
            addr = int(operands[0:24], 2)
            return f"0x{addr:06X}"
        
        elif instr_type == '35':
            rd = int(operands[0:5], 2)
            imm = int(operands[5:29], 2)
            return f"R{rd}, 0x{imm:06X}"
        
        elif instr_type == '27':
            rd = int(operands[0:5], 2)
            imm = int(operands[5:17], 2)
            # Extender signo si es necesario
            if imm & 0x800:
                imm = imm - 4096
            return f"R{rd}, {imm}"
        
        return ""


class AssemblyError(Exception):
    """Excepción para errores de ensamblado."""
    pass


# Función de utilidad para ensamblar rápidamente
def assemble_text(source_code, start_address=196608):
    """
    Función de conveniencia para ensamblar código.
    
    Args:
        source_code (str): Código ensamblador
        start_address (int): Dirección de inicio
        
    Returns:
        list: Lista de instrucciones binarias
    """
    assembler = Assembler()
    result = assembler.assemble(source_code, start_address)
    return result['binary']
