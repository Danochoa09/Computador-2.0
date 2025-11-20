"""
Módulo de Memoria para Computador 2.0
Implementa la memoria segmentada según la arquitectura del PDF:
- 0-65535: Pila (Stack)
- 65536-131071: Datos (Data)
- 131072-196607: E/S (I/O)
- 196608-1048575: Código (Code)
"""

class Memory:
    def __init__(self, size=1048576):
        """
        Inicializa la memoria del computador.
        
        Args:
            size (int): Tamaño total de la memoria en palabras de 64 bits (default: 1MB = 2^20)
        """
        self.size = size
        self.memory = [0] * size
        
        # Regiones de memoria según el PDF
        self.STACK_START = 0
        self.STACK_END = 65535
        self.DATA_START = 65536
        self.DATA_END = 131071
        self.IO_START = 131072
        self.IO_END = 196607
        self.CODE_START = 196608
        self.CODE_END = 1048575
        
        # Buffer de E/S
        self.io_buffer = []
        self.io_callbacks = {
            'read': None,
            'write': None
        }
        # Callback opcional para notificar escrituras en memoria (address, value)
        self.write_notify = None
    
    def read(self, address):
        """
        Lee una palabra de 64 bits desde la dirección especificada.
        
        Args:
            address (int): Dirección de memoria a leer
            
        Returns:
            int: Valor de 64 bits almacenado en la dirección
        """
        if not (0 <= address < self.size):
            raise ValueError(f"Dirección fuera de rango: {address} (válido: 0-{self.size-1})")
        
        # Si es región de E/S, invocar callback de lectura
        if self.IO_START <= address <= self.IO_END and self.io_callbacks['read']:
            return self.io_callbacks['read'](address)
        
        return self.memory[address]
    
    def write(self, address, value):
        """
        Escribe una palabra de 64 bits en la dirección especificada.
        
        Args:
            address (int): Dirección de memoria donde escribir
            value (int): Valor de 64 bits a escribir
        """
        if not (0 <= address < self.size):
            raise ValueError(f"Dirección fuera de rango: {address} (válido: 0-{self.size-1})")
        
        # Enmascarar a 64 bits
        value = value & 0xFFFFFFFFFFFFFFFF
        
        # Si es región de E/S, invocar callback de escritura
        if self.IO_START <= address <= self.IO_END and self.io_callbacks['write']:
            self.io_callbacks['write'](address, value)

        self.memory[address] = value

        # Notificar la escritura si se configuró el callback (para UI/logging)
        try:
            if self.write_notify:
                # Enviar dirección y valor (enteros)
                self.write_notify(address, value)
        except Exception:
            # No queremos que una excepción en el callback rompa la VM
            pass
    
    def load_program(self, instructions, start_address=None):
        """
        Carga un programa en la sección de código.
        
        Args:
            instructions (list): Lista de instrucciones binarias (strings de 64 bits)
            start_address (int, optional): Dirección de inicio. Por defecto CODE_START.
        """
        if start_address is None:
            start_address = self.CODE_START
        
        if start_address < self.CODE_START or start_address > self.CODE_END:
            raise ValueError(f"Dirección de inicio debe estar en región de código ({self.CODE_START}-{self.CODE_END})")
        
        for i, instruction in enumerate(instructions):
            addr = start_address + i
            if addr > self.CODE_END:
                raise ValueError(f"Programa demasiado grande: excede región de código en dirección {addr}")
            
            # Convertir instrucción binaria a entero
            if isinstance(instruction, str):
                self.memory[addr] = int(instruction, 2)
            else:
                self.memory[addr] = instruction & 0xFFFFFFFFFFFFFFFF
    
    def get_region_name(self, address):
        """
        Retorna el nombre de la región de memoria para una dirección dada.
        
        Args:
            address (int): Dirección de memoria
            
        Returns:
            str: Nombre de la región (STACK, DATA, I/O, CODE, UNKNOWN)
        """
        if self.STACK_START <= address <= self.STACK_END:
            return "STACK"
        elif self.DATA_START <= address <= self.DATA_END:
            return "DATA"
        elif self.IO_START <= address <= self.IO_END:
            return "I/O"
        elif self.CODE_START <= address <= self.CODE_END:
            return "CODE"
        return "UNKNOWN"
    
    def read_range(self, start, count):
        """
        Lee un rango de direcciones de memoria.
        
        Args:
            start (int): Dirección inicial
            count (int): Cantidad de palabras a leer
            
        Returns:
            list: Lista de valores de 64 bits
        """
        result = []
        for i in range(count):
            addr = start + i
            if addr >= self.size:
                break
            result.append(self.read(addr))
        return result
    
    def write_range(self, start, values):
        """
        Escribe un rango de valores en memoria.
        
        Args:
            start (int): Dirección inicial
            values (list): Lista de valores de 64 bits a escribir
        """
        for i, value in enumerate(values):
            addr = start + i
            if addr >= self.size:
                break
            self.write(addr, value)
    
    def clear_region(self, region_name):
        """
        Limpia una región completa de memoria.
        
        Args:
            region_name (str): Nombre de la región (STACK, DATA, IO, CODE)
        """
        regions = {
            'STACK': (self.STACK_START, self.STACK_END),
            'DATA': (self.DATA_START, self.DATA_END),
            'IO': (self.IO_START, self.IO_END),
            'CODE': (self.CODE_START, self.CODE_END)
        }
        
        if region_name.upper() not in regions:
            raise ValueError(f"Región inválida: {region_name}")
        
        start, end = regions[region_name.upper()]
        for addr in range(start, end + 1):
            self.memory[addr] = 0
    
    def reset(self):
        """Reinicia toda la memoria a cero."""
        self.memory = [0] * self.size
        self.io_buffer = []
    
    def set_io_callback(self, operation, callback):
        """
        Establece un callback para operaciones de E/S.
        
        Args:
            operation (str): 'read' o 'write'
            callback (callable): Función a invocar. 
                                Para 'read': callback(address) -> int
                                Para 'write': callback(address, value) -> None
        """
        if operation not in ['read', 'write']:
            raise ValueError("Operación debe ser 'read' o 'write'")
        self.io_callbacks[operation] = callback

    def set_write_notify(self, callback):
        """
        Establece un callback opcional que será invocado en cada escritura de memoria.

        El callback debe tener la firma: callback(address:int, value:int) -> None
        """
        self.write_notify = callback
    
    def get_memory_dump(self, format='hex'):
        """
        Obtiene un volcado de toda la memoria.
        
        Args:
            format (str): Formato de salida ('hex', 'dec', 'bin')
            
        Returns:
            dict: Diccionario con información de memoria por regiones
        """
        dump = {}
        for region in ['STACK', 'DATA', 'I/O', 'CODE']:
            start, end = {
                'STACK': (self.STACK_START, self.STACK_END),
                'DATA': (self.DATA_START, self.DATA_END),
                'I/O': (self.IO_START, self.IO_END),
                'CODE': (self.CODE_START, self.CODE_END)
            }[region]
            
            # Solo incluir valores no cero
            non_zero = {}
            for addr in range(start, end + 1):
                if self.memory[addr] != 0:
                    if format == 'hex':
                        non_zero[addr] = f"0x{self.memory[addr]:016X}"
                    elif format == 'bin':
                        non_zero[addr] = f"{self.memory[addr]:064b}"
                    else:
                        non_zero[addr] = self.memory[addr]
            
            dump[region] = non_zero
        
        return dump
