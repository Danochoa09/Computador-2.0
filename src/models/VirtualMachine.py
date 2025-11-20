"""
Módulo de Máquina Virtual para Computador 2.0
Integra CPU y Memoria con soporte completo para Entrada/Salida
"""

from .CPU import CPU
from .Memory import Memory
import threading
import queue


class VirtualMachine:
    def __init__(self):
        """Inicializa la máquina virtual."""
        self.cpu = CPU()
        self.memory = Memory()
        self.running = False
        self.step_mode = False
        
        # Sistema de E/S
        self.io_input_queue = queue.Queue()
        self.io_output_buffer = []
        self.io_callbacks = {
            'output': None,  # Callback para mostrar salida
            'input': None,   # Callback para solicitar entrada
            'notify': None   # Callback para notificaciones/texto (p.ej. escrituras en memoria)
        }
        
        # Configurar callbacks de E/S en la memoria
        self.memory.set_io_callback('read', self._io_read_handler)
        self.memory.set_io_callback('write', self._io_write_handler)
        # Callback para notificaciones de escrituras en memoria
        try:
            self.memory.set_write_notify(self._memory_write_notify)
        except Exception:
            pass
        
        # Direcciones especiales de E/S
        self.IO_OUTPUT = 131072  # Primera dirección de E/S para salida
        self.IO_INPUT = 131073   # Segunda dirección de E/S para entrada
        self.IO_STATUS = 131074  # Estado de E/S
    
    def _io_read_handler(self, address):
        """
        Manejador de lectura de E/S.
        
        Args:
            address (int): Dirección de E/S
            
        Returns:
            int: Valor leído
        """
        if address == self.IO_INPUT:
            # Leer de la cola de entrada
            if not self.io_input_queue.empty():
                value = self.io_input_queue.get()
                return value
            else:
                # Si no hay entrada disponible, invocar callback
                if self.io_callbacks['input']:
                    value = self.io_callbacks['input']()
                    return value
                return 0
        
        elif address == self.IO_STATUS:
            # Estado: 1 si hay datos disponibles, 0 si no
            return 1 if not self.io_input_queue.empty() else 0
        
        return self.memory.memory[address]
    
    def _io_write_handler(self, address, value):
        """
        Manejador de escritura de E/S.
        
        Args:
            address (int): Dirección de E/S
            value (int): Valor a escribir
        """
        if address == self.IO_OUTPUT:
            # Escribir a la salida
            self.io_output_buffer.append(value)
            
            # Invocar callback si existe
            if self.io_callbacks['output']:
                self.io_callbacks['output'](value)

    def _memory_write_notify(self, address, value):
        """
        Manejador interno invocado por Memory cuando ocurre una escritura.
        Reenvía la notificación al callback registrado 'notify' si existe.
        """
        # Añadir a un buffer interno de notificaciones por si el GUI quiere consultarlo
        try:
            if not hasattr(self, 'io_notify_buffer'):
                self.io_notify_buffer = []
            self.io_notify_buffer.append((address, value))
        except Exception:
            pass

        # Reenviar a GUI si hay callback
        try:
            if self.io_callbacks.get('notify'):
                self.io_callbacks['notify'](address, value)
        except Exception:
            # No queremos interrumpir la VM por errores en el callback
            pass
    
    def set_io_callback(self, operation, callback):
        """
        Establece un callback para operaciones de E/S.
        
        Args:
            operation (str): 'input' o 'output'
            callback (callable): Función a invocar
        """
        if operation in self.io_callbacks:
            self.io_callbacks[operation] = callback
        else:
            raise ValueError(f"Operación de I/O desconocida: {operation}")
    
    def send_input(self, value):
        """
        Envía un valor de entrada al computador.
        
        Args:
            value (int): Valor a enviar (64 bits)
        """
        self.io_input_queue.put(value & 0xFFFFFFFFFFFFFFFF)
    
    def get_output(self):
        """
        Obtiene todos los valores de salida acumulados.
        
        Returns:
            list: Lista de valores de salida
        """
        output = self.io_output_buffer.copy()
        return output
    
    def clear_output(self):
        """Limpia el buffer de salida."""
        self.io_output_buffer.clear()
    
    def load_program(self, binary_instructions, start_address=None, set_pc=False):
        """
        Carga un programa en memoria.

        Args:
            binary_instructions (list): Lista de instrucciones binarias de 64 bits o enteros
            start_address (int, optional): Dirección de inicio (por defecto CODE_START)
            set_pc (bool): Si True, fija el PC al start_address después de cargar.
        """
        if start_address is None:
            start_address = self.memory.CODE_START

        # Delegar la carga a la memoria (que valida límites)
        self.memory.load_program(binary_instructions, start_address)

        # Inicializar punteros de pila/stack (siempre útil después de cargar)
        try:
            self.cpu.SP = self.memory.STACK_END
            self.cpu.FP = self.memory.STACK_END
        except Exception:
            pass

        # Fijar PC solo si se indicó explícitamente
        if set_pc:
            try:
                self.cpu.PC = start_address
            except Exception:
                pass

        # Guardar metadatos sobre la última carga para la UI
        self.last_loaded_address = start_address
        try:
            self.last_loaded_size = len(list(binary_instructions))
        except Exception:
            self.last_loaded_size = None
    
    def step(self):
        """
        Ejecuta una sola instrucción.
        
        Returns:
            bool: True si debe continuar ejecutando, False si debe detenerse
        """
        if self.cpu.halted:
            return False
        
        if self.cpu.PC >= len(self.memory.memory):
            return False
        
        try:
            # Leer instrucción en PC
            instruction_int = self.memory.read(self.cpu.PC)
            instruction_bin = format(instruction_int, '064b')
            
            # Decodificar
            instruction_data = self.cpu.decode_instruction(instruction_bin)
            
            # Incrementar PC antes de ejecutar (algunas instrucciones lo modificarán)
            self.cpu.PC += 1
            
            # Ejecutar
            continue_exec = self.cpu.execute_instruction(instruction_data, self.memory)
            
            return continue_exec and not self.cpu.halted
        
        except Exception as e:
            print(f"Error en step: {e}")
            return False
    
    def run(self, max_steps=None):
        """
        Ejecuta el programa completo.
        
        Args:
            max_steps (int, optional): Máximo número de pasos (para evitar loops infinitos)
        """
        self.running = True
        steps = 0
        
        while self.running and self.step():
            if self.step_mode:
                break
            
            steps += 1
            if max_steps and steps >= max_steps:
                print(f"Advertencia: Alcanzado límite de {max_steps} pasos")
                break
        
        self.running = False
    
    def run_async(self, callback=None, max_steps=None):
        """
        Ejecuta el programa en un hilo separado.
        
        Args:
            callback (callable, optional): Función a invocar cuando termine
            max_steps (int, optional): Máximo número de pasos
        """
        def _run_thread():
            self.run(max_steps)
            if callback:
                callback()
        
        thread = threading.Thread(target=_run_thread, daemon=True)
        thread.start()
    
    def stop(self):
        """Detiene la ejecución."""
        self.running = False
        self.cpu.halted = True
    
    def reset(self):
        """Reinicia la máquina virtual a su estado inicial."""
        self.cpu.reset()
        self.memory.reset()
        self.running = False
        self.step_mode = False
        self.io_input_queue = queue.Queue()
        self.io_output_buffer = []
    
    def get_state(self):
        """
        Obtiene el estado completo de la máquina virtual.
        
        Returns:
            dict: Diccionario con CPU, memoria y estado de E/S
        """
        cpu_state = self.cpu.get_state()
        
        return {
            'cpu': cpu_state,
            'memory_regions': {
                'stack': (self.memory.STACK_START, self.memory.STACK_END),
                'data': (self.memory.DATA_START, self.memory.DATA_END),
                'io': (self.memory.IO_START, self.memory.IO_END),
                'code': (self.memory.CODE_START, self.memory.CODE_END)
            },
            'io': {
                'output_buffer': self.io_output_buffer.copy(),
                'input_available': not self.io_input_queue.empty()
            },
            'running': self.running
        }
    
    def get_instruction_at(self, address):
        """
        Obtiene la instrucción en una dirección específica (decodificada).
        
        Args:
            address (int): Dirección de memoria
            
        Returns:
            dict: Instrucción decodificada
        """
        try:
            instruction_int = self.memory.read(address)
            instruction_bin = format(instruction_int, '064b')
            return self.cpu.decode_instruction(instruction_bin)
        except Exception as e:
            return {'error': str(e)}
    
    def load_data(self, data_dict, start_address=None):
        """
        Carga datos en la sección de datos de la memoria.
        
        Args:
            data_dict (dict): Diccionario {offset: value}
            start_address (int, optional): Dirección base (default: DATA_START)
        """
        if start_address is None:
            start_address = self.memory.DATA_START
        
        for offset, value in data_dict.items():
            address = start_address + offset
            if address > self.memory.DATA_END:
                raise ValueError(f"Dirección de datos fuera de rango: {address}")
            self.memory.write(address, value)
    
    def dump_memory_region(self, region_name, format='hex'):
        """
        Obtiene un volcado de una región de memoria.
        
        Args:
            region_name (str): Nombre de la región (STACK, DATA, IO, CODE)
            format (str): Formato de salida ('hex', 'dec', 'bin')
            
        Returns:
            dict: Diccionario {address: value}
        """
        regions = {
            'STACK': (self.memory.STACK_START, self.memory.STACK_END),
            'DATA': (self.memory.DATA_START, self.memory.DATA_END),
            'IO': (self.memory.IO_START, self.memory.IO_END),
            'CODE': (self.memory.CODE_START, self.memory.CODE_END)
        }
        
        if region_name.upper() not in regions:
            raise ValueError(f"Región inválida: {region_name}")
        
        start, end = regions[region_name.upper()]
        result = {}
        
        for addr in range(start, end + 1):
            value = self.memory.read(addr)
            if value != 0:  # Solo incluir valores no cero
                if format == 'hex':
                    result[addr] = f"0x{value:016X}"
                elif format == 'bin':
                    result[addr] = f"{value:064b}"
                else:
                    result[addr] = value
        
        return result
    
    def set_breakpoint(self, address):
        """
        Establece un breakpoint en una dirección (para futuras implementaciones).
        
        Args:
            address (int): Dirección del breakpoint
        """
        # TODO: Implementar sistema de breakpoints
        pass
    
    def print_state(self):
        """Imprime el estado actual de la máquina virtual."""
        state = self.get_state()
        cpu = state['cpu']
        
        print("=" * 60)
        print("ESTADO DE LA MÁQUINA VIRTUAL")
        print("=" * 60)
        
        # Registros especiales
        print(f"\nRegistros Especiales:")
        print(f"  PC (R0):     0x{cpu['PC']:016X} ({cpu['PC']})")
        print(f"  SP (R1):     0x{cpu['SP']:016X} ({cpu['SP']})")
        print(f"  FP (R2):     0x{cpu['FP']:016X} ({cpu['FP']})")
        print(f"  ESTADO (R3): 0x{cpu['ESTADO']:016X} ({cpu['ESTADO']})")
        
        # Banderas
        flags = cpu['flags']
        print(f"\nBanderas:")
        print(f"  Zero:     {flags['zero']}")
        print(f"  Positive: {flags['positive']}")
        print(f"  Negative: {flags['negative']}")
        print(f"  Overflow: {flags['overflow']}")
        
        # Registros generales (solo no ceros)
        print(f"\nRegistros Generales (no cero):")
        for i, value in enumerate(cpu['registers']):
            if value != 0 and i > 3:  # Omitir registros especiales
                print(f"  R{i:02d}: 0x{value:016X} ({value})")
        
        # E/S
        io = state['io']
        print(f"\nEstado de E/S:")
        print(f"  Buffer de salida: {len(io['output_buffer'])} valores")
        print(f"  Entrada disponible: {io['input_available']}")
        
        print(f"\nEstado: {'CORRIENDO' if state['running'] else 'DETENIDO'}")
        print("=" * 60)


class VMError(Exception):
    """Excepción para errores de la máquina virtual."""
    pass
