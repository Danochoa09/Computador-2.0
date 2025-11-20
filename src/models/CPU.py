"""
Módulo de CPU para Computador 2.0
Implementa la Unidad Central de Proceso con 32 registros de 64 bits
y soporte para el ISA completo definido en ISA.json y opcodes.json
"""

import json
from pathlib import Path


class CPU:
    def __init__(self):
        """Inicializa la CPU con 32 registros de 64 bits."""
        # 32 registros de propósito general de 64 bits
        self.registers = [0] * 32
        
        # Registros especiales (aliases de los primeros registros)
        # R0 = PC (Program Counter)
        # R1 = SP (Stack Pointer)
        # R2 = FP (Frame Pointer)
        # R3 = ESTADO (Registro de estado/flags)
        # R31 = Registro de retorno de funciones
        
        # Banderas
        self.flag_zero = False
        self.flag_positive = False
        self.flag_negative = False
        self.flag_overflow = False
        
        # Cargar definiciones del ISA
        self.load_isa()
        
        # Control de ejecución
        self.halted = False
    
    @property
    def PC(self):
        """Program Counter (R0)"""
        return self.registers[0]
    
    @PC.setter
    def PC(self, value):
        self.registers[0] = value & 0xFFFFFFFFFFFFFFFF
    
    @property
    def SP(self):
        """Stack Pointer (R1)"""
        return self.registers[1]
    
    @SP.setter
    def SP(self, value):
        self.registers[1] = value & 0xFFFFFFFFFFFFFFFF
    
    @property
    def FP(self):
        """Frame Pointer (R2)"""
        return self.registers[2]
    
    @FP.setter
    def FP(self, value):
        self.registers[2] = value & 0xFFFFFFFFFFFFFFFF
    
    @property
    def ESTADO(self):
        """Registro de estado (R3)"""
        return self.registers[3]
    
    @ESTADO.setter
    def ESTADO(self, value):
        self.registers[3] = value & 0xFFFFFFFFFFFFFFFF
    
    def load_isa(self):
        """Carga las definiciones del ISA desde los archivos JSON."""
        try:
            # Buscar archivos ISA.json y opcodes.json
            base_path = Path(__file__).parent.parent.parent
            isa_path = base_path / "ISA.json"
            opcodes_path = base_path / "opcodes.json"
            
            with open(isa_path, 'r', encoding='utf-8') as f:
                self.isa = json.load(f)
            
            with open(opcodes_path, 'r', encoding='utf-8') as f:
                self.opcodes = json.load(f)
            
            # Crear mapeo inverso: opcode -> instrucción
            self.opcode_map = {}
            for opcode_len, opcodes_list in self.opcodes.items():
                instr_names = self.isa[opcode_len]
                for i, opcode in enumerate(opcodes_list):
                    self.opcode_map[opcode] = {
                        'name': instr_names[i],
                        'type': opcode_len
                    }
        
        except FileNotFoundError as e:
            raise RuntimeError(f"No se encontraron archivos de ISA: {e}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Error al parsear archivos JSON: {e}")
    
    def decode_instruction(self, instruction):
        """
        Decodifica una instrucción de 64 bits.
        
        Args:
            instruction (str o int): Instrucción de 64 bits (binario como string o entero)
            
        Returns:
            dict: Diccionario con información de la instrucción decodificada
        """
        # Convertir a string binario si es necesario
        if isinstance(instruction, int):
            instruction = format(instruction, '064b')
        elif len(instruction) != 64:
            raise ValueError(f"Instrucción inválida: debe tener 64 bits, tiene {len(instruction)}")
        
        # Intentar detectar el opcode (de más largo a más corto para evitar falsas coincidencias)
        for opcode_len in ['64', '59', '54', '40', '35', '27']:
            opcodes_list = self.opcodes.get(opcode_len, [])
            for i, opcode in enumerate(opcodes_list):
                if instruction.startswith(opcode):
                    instr_name = self.isa[opcode_len][i]
                    operands = instruction[len(opcode):]
                    
                    return {
                        'name': instr_name,
                        'type': opcode_len,
                        'opcode': opcode,
                        'operands': operands,
                        'full': instruction
                    }
        
        raise ValueError(f"Opcode no reconocido en instrucción: {instruction[:20]}...")
    
    def execute_instruction(self, instruction_data, memory):
        """
        Ejecuta una instrucción decodificada.
        
        Args:
            instruction_data (dict): Instrucción decodificada
            memory (Memory): Objeto de memoria
            
        Returns:
            bool: True si debe continuar ejecutando, False si debe detenerse
        """
        name = instruction_data['name']
        operands = instruction_data['operands']
        instr_type = instruction_data['type']
        
        try:
            # Formato C (64 bits) - Sin operandos
            if instr_type == '64':
                return self._execute_format_c(name)
            
            # Formato RR (59 bits) - Un registro
            elif instr_type == '59':
                return self._execute_format_rr(name, operands, memory)
            
            # Formato R (54 bits) - Tres registros
            elif instr_type == '54':
                return self._execute_format_r(name, operands, memory)
            
            # Formato J (40 bits) - Saltos
            elif instr_type == '40':
                return self._execute_format_j(name, operands, memory)
            
            # Formato I (35 bits) - Registro + Inmediato largo
            elif instr_type == '35':
                return self._execute_format_i(name, operands, memory)
            
            # Formato II (27 bits) - Registro + Inmediato corto
            elif instr_type == '27':
                return self._execute_format_ii(name, operands, memory)
            
            else:
                raise ValueError(f"Tipo de instrucción desconocido: {instr_type}")
        
        except Exception as e:
            raise RuntimeError(f"Error ejecutando {name}: {e}")
    
    def _execute_format_c(self, name):
        """Ejecuta instrucciones de formato C (64 bits - sin operandos)."""
        if name == 'PROCRASTINA':
            # NOP - No Operation
            pass
        
        elif name == 'VUELVE':
            # Return - restaurar PC desde R31
            self.PC = self.registers[31]
        
        elif name == 'PARA':
            # Halt - detener ejecución
            self.halted = True
            return False
        
        return True
    
    def _execute_format_rr(self, name, operands, memory):
        """Ejecuta instrucciones de formato RR (59 bits - un registro)."""
        rd = int(operands[0:5], 2)  # 5 bits para registro destino
        
        if name == 'NOT':
            self.registers[rd] = ~self.registers[rd] & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'LIMP':
            self.registers[rd] = 0
        
        elif name == 'INCRE':
            self.registers[rd] = (self.registers[rd] + 1) & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'DECRE':
            self.registers[rd] = (self.registers[rd] - 1) & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'APILA':
            # Push: decrementar SP y guardar valor
            self.SP -= 8
            memory.write(self.SP, self.registers[rd])
        
        elif name == 'DESAPILA':
            # Pop: leer valor e incrementar SP
            self.registers[rd] = memory.read(self.SP)
            self.SP += 8
        
        self.update_flags(self.registers[rd])
        return True
    
    def _execute_format_r(self, name, operands, memory):
        """Ejecuta instrucciones de formato R (54 bits - dos registros)."""
        # Format R: opcode (54) + rd (5) + rs (5) = 64 bits
        # Para instrucciones de 3 operandos, usamos: INSTR Rd, Rd, Rs (el primer operando es src y dst)
        rd = int(operands[0:5], 2)    # 5 bits destino
        rs = int(operands[5:10], 2)   # 5 bits fuente
        # No hay bits para rt en este formato
        
        if name == 'SUMA':
            # SUMA Rd, Rs: Rd = Rd + Rs
            result = self.registers[rd] + self.registers[rs]
            self.flag_overflow = result > 0xFFFFFFFFFFFFFFFF
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'RESTA':
            # RESTA Rd, Rs: Rd = Rd - Rs
            result = self.registers[rd] - self.registers[rs]
            self.flag_overflow = result < 0
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'MULT':
            # MULT Rd, Rs: Rd = Rd * Rs
            result = self.registers[rd] * self.registers[rs]
            self.flag_overflow = result > 0xFFFFFFFFFFFFFFFF
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'DIVI':
            # DIVI Rd, Rs: Rd = Rd / Rs
            if self.registers[rs] != 0:
                self.registers[rd] = self.registers[rd] // self.registers[rs]
            else:
                self.flag_overflow = True
                self.registers[rd] = 0
        
        elif name == 'AND':
            self.registers[rd] = self.registers[rd] & self.registers[rs]
        
        elif name == 'OR':
            self.registers[rd] = self.registers[rd] | self.registers[rs]
        
        elif name == 'XOR':
            self.registers[rd] = self.registers[rd] ^ self.registers[rs]
        
        elif name == 'COMP':
            # Comparación: rd - rs (solo actualiza flags, no guarda resultado)
            result = self.registers[rd] - self.registers[rs]
            self.update_flags(result & 0xFFFFFFFFFFFFFFFF)
            return True
        
        elif name == 'COPIA':
            # COPIA Rd, Rs: Rd = Rs
            self.registers[rd] = self.registers[rs]
        
        elif name == 'CARGAIND':
            # Load indexed: rd = memory[rd + rs]
            addr = (self.registers[rd] + self.registers[rs]) & 0xFFFFFFFFFFFFFFFF
            self.registers[rd] = memory.read(addr)
        
        elif name == 'GUARDIND':
            # Store indexed: memory[rd + rs] = rd (antes de calcular)
            val = self.registers[rd]
            addr = (self.registers[rd] + self.registers[rs]) & 0xFFFFFFFFFFFFFFFF
            memory.write(addr, val)
        
        self.update_flags(self.registers[rd])
        return True
    
    def _execute_format_j(self, name, operands, memory):
        """Ejecuta instrucciones de formato J (40 bits - saltos)."""
        addr = int(operands[0:24], 2)  # 24 bits de dirección
        
        if name == 'SALTA':
            self.PC = addr
        
        elif name == 'LLAMA':
            # Call: guardar dirección de retorno en R31 y saltar
            self.registers[31] = self.PC
            self.PC = addr
        
        elif name == 'SICERO':
            if self.flag_zero:
                self.PC = addr
        
        elif name == 'SINCERO':
            if not self.flag_zero:
                self.PC = addr
        
        elif name == 'SIPOS':
            if self.flag_positive:
                self.PC = addr
        
        elif name == 'SINEG':
            if self.flag_negative:
                self.PC = addr
        
        elif name == 'SIOVERFL':
            if self.flag_overflow:
                self.PC = addr
        
        elif name == 'SIMAYOR':
            # Mayor que (no zero y no negative)
            if not self.flag_zero and not self.flag_negative:
                self.PC = addr
        
        elif name == 'SIMENOR':
            if self.flag_negative:
                self.PC = addr
        
        elif name == 'INTERRUP':
            # Interrupción - guardar estado y saltar a manejador
            self.SP -= 8
            memory.write(self.SP, self.PC)
            self.SP -= 8
            memory.write(self.SP, self.ESTADO)
            self.PC = addr
        
        return True
    
    def _execute_format_i(self, name, operands, memory):
        """Ejecuta instrucciones de formato I (35 bits - registro + inmediato largo)."""
        rd = int(operands[0:5], 2)     # 5 bits registro
        imm = int(operands[5:29], 2)   # 24 bits inmediato (sin signo)
        
        if name == 'CARGA':
            # Load: rd = memory[imm]
            self.registers[rd] = memory.read(imm)
        
        elif name == 'GUARD':
            # Store: memory[imm] = rd
            memory.write(imm, self.registers[rd])
        
        elif name == 'SIREGCERO':
            # Branch if register zero: if rd == 0 then PC = imm
            if self.registers[rd] == 0:
                self.PC = imm
        
        elif name == 'SIREGNCERO':
            # Branch if register not zero: if rd != 0 then PC = imm
            if self.registers[rd] != 0:
                self.PC = imm
        
        return True
    
    def _execute_format_ii(self, name, operands, memory):
        """Ejecuta instrucciones de formato II (27 bits - registro + inmediato corto)."""
        rd = int(operands[0:5], 2)     # 5 bits registro
        imm = int(operands[5:17], 2)   # 12 bits inmediato
        
        # Extender signo del inmediato de 12 bits a 64 bits
        if imm & 0x800:  # Si el bit de signo está activado
            imm = imm | 0xFFFFFFFFFFFFF000  # Extender con 1s
        
        if name == 'ICARGA':
            # Load immediate: rd = imm
            self.registers[rd] = imm & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'ISUMA':
            result = self.registers[rd] + imm
            self.flag_overflow = result > 0xFFFFFFFFFFFFFFFF or result < 0
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'IRESTA':
            result = self.registers[rd] - imm
            self.flag_overflow = result < 0
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'IMULT':
            result = self.registers[rd] * imm
            self.flag_overflow = result > 0xFFFFFFFFFFFFFFFF
            self.registers[rd] = result & 0xFFFFFFFFFFFFFFFF
        
        elif name == 'IDIVI':
            if imm != 0:
                self.registers[rd] = self.registers[rd] // imm
            else:
                self.flag_overflow = True
                self.registers[rd] = 0
        
        elif name == 'IAND':
            self.registers[rd] = self.registers[rd] & (imm & 0xFFFFFFFFFFFFFFFF)
        
        elif name == 'IOR':
            self.registers[rd] = self.registers[rd] | (imm & 0xFFFFFFFFFFFFFFFF)
        
        elif name == 'IXOR':
            self.registers[rd] = self.registers[rd] ^ (imm & 0xFFFFFFFFFFFFFFFF)
        
        elif name == 'ICOMP':
            # Compare immediate: rd - imm (solo actualiza flags)
            result = self.registers[rd] - imm
            self.update_flags(result & 0xFFFFFFFFFFFFFFFF)
            return True
        
        self.update_flags(self.registers[rd])
        return True
    
    def update_flags(self, result):
        """
        Actualiza las banderas según el resultado de una operación.
        
        Args:
            result (int): Resultado de 64 bits de una operación
        """
        # Enmascarar a 64 bits
        result = result & 0xFFFFFFFFFFFFFFFF
        
        # Flag Zero
        self.flag_zero = (result == 0)
        
        # Flag Positive (considerando complemento a 2)
        self.flag_positive = (0 < result < 0x8000000000000000)
        
        # Flag Negative (considerando complemento a 2)
        self.flag_negative = (result >= 0x8000000000000000)
        
        # Actualizar registro ESTADO con las banderas
        flags = 0
        if self.flag_zero:
            flags |= 0b0001
        if self.flag_positive:
            flags |= 0b0010
        if self.flag_negative:
            flags |= 0b0100
        if self.flag_overflow:
            flags |= 0b1000
        
        self.registers[3] = flags
    
    def reset(self):
        """Reinicia la CPU a su estado inicial."""
        self.registers = [0] * 32
        self.flag_zero = False
        self.flag_positive = False
        self.flag_negative = False
        self.flag_overflow = False
        self.halted = False
    
    def get_state(self):
        """
        Obtiene el estado completo de la CPU.
        
        Returns:
            dict: Diccionario con todos los registros y banderas
        """
        return {
            'registers': self.registers.copy(),
            'PC': self.PC,
            'SP': self.SP,
            'FP': self.FP,
            'ESTADO': self.ESTADO,
            'flags': {
                'zero': self.flag_zero,
                'positive': self.flag_positive,
                'negative': self.flag_negative,
                'overflow': self.flag_overflow
            },
            'halted': self.halted
        }
