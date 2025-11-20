"""
Interfaz Gráfica para Computador 2.0
GUI con Tkinter para el emulador del Computador 2.0
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import sys
import re
import json
from pathlib import Path

# Agregar el directorio raíz al path para imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.models.VirtualMachine import VirtualMachine
from src.models.Assembler import Assembler
from src.models.LinkerLoader import LinkerLoader
from src.models.Compiler import Compiler


class EmuladorGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Computador 2.0 - Emulador")
        self.geometry("1400x900")
        self.configure(bg='#f0f0f0')
        
        # Inicializar componentes
        self.vm = VirtualMachine()
        self.assembler = Assembler()
        self.linker = LinkerLoader()
        self.compiler = Compiler()
        
        # Estado
        self.loaded_binary = []
        self.step_mode = False
        
        # Configurar callbacks de E/S
        self.vm.set_io_callback('output', self._io_output_callback)
        # Callback para notificaciones (escrituras en memoria y mensajes informativos)
        try:
            self.vm.set_io_callback('notify', self._io_notify_callback)
        except Exception:
            pass
        
        # Crear interfaz
        self._crear_interfaz()
        
        # Actualizar vista inicial
        self._actualizar_vista()
    
    def _crear_interfaz(self):
        """Crea la interfaz principal."""
        # Frame principal con 3 columnas
        main_frame = tk.Frame(self, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=2)
        main_frame.columnconfigure(1, weight=2)
        main_frame.columnconfigure(2, weight=2)
        main_frame.rowconfigure(0, weight=1)
        
        # Columna 1: Editor de código y salida E/S
        self._crear_panel_codigo(main_frame)
        
        # Columna 2: Registros y banderas
        self._crear_panel_registros(main_frame)
        
        # Columna 3: Memoria
        self._crear_panel_memoria(main_frame)
        
        # Panel de ejecución se crea dentro del panel de código (ver _crear_panel_codigo)
        
        # Barra de estado
        self.status_var = tk.StringVar(value="Listo")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _crear_panel_codigo(self, parent):
        """Crea el panel de código."""
        frame = tk.Frame(parent, bg='#f0f0f0')
        frame.grid(row=0, column=0, sticky="nsew", padx=5)
        
        # Subframe superior: Editor
        editor_frame = ttk.LabelFrame(frame, text="Código Fuente / Binario", padding=10)
        editor_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        # Información de entrada: autodetección de formato (ASM / BIN / alto nivel)
        mode_frame = tk.Frame(editor_frame)
        mode_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(mode_frame, text="Codigo: ").pack(side=tk.LEFT)
        
        # Editor
        self.code_text = scrolledtext.ScrolledText(
            editor_frame,
            width=100,
            height=20,
            font=('Courier New', 10),
            wrap=tk.NONE
        )
        self.code_text.pack(fill=tk.BOTH, expand=True)
        
        # Botones de código
        btn_frame = tk.Frame(editor_frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Button(btn_frame, text="Cargar", command=self._cargar_archivo).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="📝 Ventana de Compilación", command=self._abrir_ventana_compilacion).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Compilar", command=self._compilar_codigo).pack(side=tk.LEFT, padx=2)

        # Campo: dirección donde guardar (hex)
        ttk.Label(btn_frame, text="Guardar desde (hex):").pack(side=tk.LEFT, padx=(12,2))
        self.save_addr_entry = ttk.Entry(btn_frame, width=12)
        # Por defecto dejar en la dirección de código (sin 0x)
        self.save_addr_entry.insert(0, hex(self.vm.memory.CODE_START)[2:])
        self.save_addr_entry.pack(side=tk.LEFT, padx=2)

        # Botón: Guardar binario desde la dirección indicada
        ttk.Button(btn_frame, text="Guardar", command=self._guardar_binario_desde_direccion).pack(side=tk.LEFT, padx=6)

        # Campo: dirección de ejecución (hex)
        ttk.Label(btn_frame, text="Ejecutar:").pack(side=tk.LEFT, padx=(12,2))
        self.run_addr_entry = ttk.Entry(btn_frame, width=12)
        self.run_addr_entry.insert(0, "")  # vacío por defecto -> usa PC o última carga
        self.run_addr_entry.pack(side=tk.LEFT, padx=2)

        ttk.Button(btn_frame, text="▶ Ejecutar", command=self._ejecutar_desde_direccion).pack(side=tk.LEFT, padx=6)

        ttk.Button(btn_frame, text="Limpiar", command=lambda: self.code_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)
        # Insertar controles de ejecución justo debajo del editor y antes de la terminal E/S
        self._crear_panel_controles(parent=frame)
        
        # Subframe inferior: Terminal E/S
        io_frame = ttk.LabelFrame(frame, text="Terminal E/S", padding=10)
        io_frame.pack(fill=tk.BOTH, expand=True)
        
        # Terminal de salida
        self.io_output = scrolledtext.ScrolledText(
            io_frame,
            width=50,
            height=10,
            font=('Courier New', 9),
            bg='#000000',
            fg='#00ff00',
            state=tk.DISABLED
        )
        self.io_output.pack(fill=tk.BOTH, expand=True)
        
        # Entrada
        input_frame = tk.Frame(io_frame)
        input_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(input_frame, text="Entrada:").pack(side=tk.LEFT)
        self.io_input_entry = ttk.Entry(input_frame, width=30)
        self.io_input_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.io_input_entry.bind('<Return>', lambda e: self._enviar_entrada())
        
        ttk.Button(input_frame, text="Enviar", command=self._enviar_entrada).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="Limpiar", command=self._limpiar_terminal).pack(side=tk.LEFT, padx=2)
    
    def _crear_panel_registros(self, parent):
        """Crea el panel de registros."""
        frame = tk.Frame(parent, bg='#f0f0f0')
        frame.grid(row=0, column=1, sticky="nsew", padx=5)
        
        # Registros
        reg_frame = ttk.LabelFrame(frame, text="Registros", padding=10)
        reg_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        # Selector de formato de registros (hex/decimal/bin)
        fmt_frame = tk.Frame(reg_frame)
        fmt_frame.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(fmt_frame, text="Formato:").pack(side=tk.LEFT)
        self.reg_format = ttk.Combobox(fmt_frame, values=["hex", "decimal", "bin"], width=10)
        self.reg_format.set("hex")
        self.reg_format.pack(side=tk.LEFT, padx=5)
        self.reg_format.bind('<<ComboboxSelected>>', lambda e: self._actualizar_vista())

        # Tabla de registros (una sola columna de valor, el formato se controla arriba)
        columns = ("Registro", "Valor")
        self.reg_tree = ttk.Treeview(reg_frame, columns=columns, show='headings', height=25)

        for col in columns:
            self.reg_tree.heading(col, text=col)

        self.reg_tree.column("Registro", width=20)
        self.reg_tree.column("Valor", width=100)
        
        # Scrollbar
        reg_scroll = ttk.Scrollbar(reg_frame, orient=tk.VERTICAL, command=self.reg_tree.yview)
        self.reg_tree.configure(yscrollcommand=reg_scroll.set)
        
        self.reg_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        reg_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Panel de banderas
        flag_frame = ttk.LabelFrame(frame, text="Banderas (Flags)", padding=10)
        flag_frame.pack(fill=tk.X)
        
        self.flag_labels = {}
        flag_names = [('Zero', 'Z'), ('Positive', 'P'), ('Negative', 'N'), ('Overflow', 'O')]
        
        for i, (flag, short) in enumerate(flag_names):
            lbl_frame = tk.Frame(flag_frame, relief=tk.SUNKEN, bd=2)
            lbl_frame.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="ew")
            
            lbl = tk.Label(lbl_frame, text=f"{short}: 0", font=('Arial', 11, 'bold'), width=12)
            lbl.pack()
            self.flag_labels[flag] = lbl
        
        flag_frame.columnconfigure(0, weight=1)
        flag_frame.columnconfigure(1, weight=1)
    
    def _crear_panel_memoria(self, parent):
        """Crea el panel de memoria."""
        frame = ttk.LabelFrame(parent, text="Memoria", padding=10)
        frame.grid(row=0, column=2, sticky="nsew", padx=5)
        
        # Controles
        ctrl_frame = tk.Frame(frame)
        ctrl_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Fila 1: Dirección y cantidad
        row1 = tk.Frame(ctrl_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="Inicio (hex):").pack(side=tk.LEFT)
        self.mem_addr = ttk.Entry(row1, width=12)
        self.mem_addr.insert(0, "30000")  # CODE_START en hex
        self.mem_addr.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="Cantidad:").pack(side=tk.LEFT)
        self.mem_count = ttk.Entry(row1, width=8)
        self.mem_count.insert(0, "32")
        self.mem_count.pack(side=tk.LEFT, padx=5)
        
        # Fila 2: Región y formato
        row2 = tk.Frame(ctrl_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="Región:").pack(side=tk.LEFT)
        self.mem_region = ttk.Combobox(row2, values=["STACK", "DATA", "I/O", "CODE"], width=10)
        self.mem_region.set("CODE")
        self.mem_region.pack(side=tk.LEFT, padx=5)
        self.mem_region.bind('<<ComboboxSelected>>', self._cambiar_region)
        
        ttk.Label(row2, text="Formato:").pack(side=tk.LEFT)
        self.mem_format = ttk.Combobox(row2, values=["hex", "decimal", "bin"], width=8)
        self.mem_format.set("hex")
        self.mem_format.pack(side=tk.LEFT, padx=5)
        
        # Botón actualizar
        ttk.Button(ctrl_frame, text="Mostrar Memoria", command=self._mostrar_memoria).pack(fill=tk.X, pady=2)
        
        # Área de memoria
        self.mem_text = scrolledtext.ScrolledText(
            frame,
            width=30,
            height=30,
            font=('Courier New', 9),
            wrap=tk.NONE
        )
        self.mem_text.pack(fill=tk.BOTH, expand=True, pady=5)
    
    def _crear_panel_controles(self, parent=None):
        """Crea el panel de controles de ejecución paso a paso.
        
        Nuevo diseño:
        - Campo para dirección de inicio
        - Botón "Iniciar Paso" para comenzar ejecución paso a paso
        - Botón "Paso" para avanzar una instrucción
        - Se actualiza automáticamente la vista después de cada paso
        - Muestra la instrucción ejecutada en la terminal
        """
        container = parent if parent is not None else self
        frame = ttk.LabelFrame(container, text="Control de Ejecución (Paso a Paso)", padding=8)
        # Si se llamó con un parent (dentro del panel de código), empacar localmente
        if parent is not None:
            frame.pack(fill=tk.X, pady=(6, 6))
        else:
            frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Frame para dirección y controles
        ctrl_frame = tk.Frame(frame)
        ctrl_frame.pack(fill=tk.X)
        
        # Dirección de inicio
        ttk.Label(ctrl_frame, text="Dirección de inicio (hex):").pack(side=tk.LEFT, padx=(0, 5))
        self.step_addr_entry = ttk.Entry(ctrl_frame, width=12)
        self.step_addr_entry.insert(0, "30000")  # CODE_START por defecto
        self.step_addr_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        # Botones de control
        ttk.Button(ctrl_frame, text="🔹 Iniciar Paso", command=self._iniciar_paso, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="▶ Paso", command=self._paso, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="🔄 Reiniciar", command=self._reiniciar, width=12).pack(side=tk.LEFT, padx=5)

    
    # === Manejadores de eventos ===
    
    def _abrir_asm(self):
        """Abre un archivo de código ensamblador."""
        filepath = filedialog.askopenfilename(
            title="Abrir archivo ASM",
            filetypes=[("Archivos ASM", "*.asm"), ("Archivos de texto", "*.txt"), ("Todos", "*.*")]
        )
        if filepath:
            # Reiniciar la VM antes de cargar un nuevo archivo
            self.vm.reset()
            self.loaded_binary = None
            self._limpiar_terminal()
            
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.code_text.delete('1.0', tk.END)
            self.code_text.insert('1.0', content)
            self.code_mode.set("asm")
            self.status_var.set(f"Cargado: {filepath}")
    
    def _abrir_binario(self):
        """Abre un archivo binario."""
        filepath = filedialog.askopenfilename(
            title="Abrir archivo binario",
            filetypes=[("Archivos BIN", "*.bin"), ("Todos", "*.*")]
        )
        if filepath:
            # Reiniciar la VM antes de cargar un nuevo archivo
            self.vm.reset()
            self.loaded_binary = None
            self._limpiar_terminal()
            
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.code_text.delete('1.0', tk.END)
            self.code_text.insert('1.0', content)
            self.code_mode.set("bin")
            self.status_var.set(f"Cargado: {filepath}")
    
    def _guardar_binario(self):
        """Guarda el código binario actual."""
        if not self.loaded_binary:
            messagebox.showwarning("Advertencia", "No hay código binario para guardar")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Guardar binario",
            defaultextension=".bin",
            filetypes=[("Archivos BIN", "*.bin"), ("Todos", "*.*")]
        )
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                for instr in self.loaded_binary:
                    f.write(instr + '\n')
            self.status_var.set(f"Guardado: {filepath}")
    
    def _cargar_archivo(self):
        """Carga un archivo de texto."""
        filepath = filedialog.askopenfilename(
            title="Abrir archivo",
            filetypes=[("Archivos de texto/ASM/BIN", "*.asm *.bin *.txt"), ("Todos", "*.*")]
        )
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.code_text.delete('1.0', tk.END)
            self.code_text.insert('1.0', content)
            self.status_var.set(f"Cargado: {filepath}")
    
    def _compilar_codigo(self):
        """Compila/ensambla el código según su tipo (auto-detecta binario/ASM/alto nivel)."""
        code = self.code_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para compilar")
            return

        # Reiniciar la VM antes de compilar código nuevo
        self.vm.reset()
        self.loaded_binary = None
        self._limpiar_terminal()
        
        lines = [l.strip() for l in code.splitlines() if l.strip()]

        def is_binary_lines(lines_list):
            if not lines_list:
                return False
            for l in lines_list:
                if not set(l).issubset({'0', '1'}):
                    return False
                if len(l) > 128 or len(l) < 1:
                    return False
            return True

        def is_high_level_code(text):
            # Detectar código de alto nivel por palabras clave
            high_level_keywords = ['int ', 'return ', 'if ', 'while ', 'for ', '{', '}', '(', ')']
            txt_lower = text.lower()
            # Si tiene varias características de alto nivel, es alto nivel
            matches = sum(1 for kw in high_level_keywords if kw in txt_lower)
            return matches >= 3
        
        def is_asm_text(text):
            # Heurística sencilla: presencia de mnemónicos, comas o ':' (etiquetas)
            # PERO: si parece código de alto nivel, no es ASM
            if is_high_level_code(text):
                return False
            
            txt = text.upper()
            # Check common separators
            if ',' in text or ':' in text:
                return True
            # Check presence of known mnemonics from assembler (if available)
            try:
                mnemonics = list(self.assembler.mnemonic_map.keys())
                for m in mnemonics:
                    if '\n' + m in '\n' + txt or txt.startswith(m + ' ') or (' ' + m + ' ') in txt:
                        return True
            except Exception:
                pass
            # Fallback: presence of register names like R0, R1
            if any(re.search(r'\bR\d{1,2}\b', line.upper()) for line in lines):
                return True
            return False

        # 1) Si son líneas binarias -> cargar directamente
        if is_binary_lines(lines):
            self.loaded_binary = lines
            self.code_text.delete('1.0', tk.END)
            for instr in self.loaded_binary:
                self.code_text.insert(tk.END, instr + '\n')
            self.status_var.set(f"Detectado binario: {len(self.loaded_binary)} instrucciones")
            messagebox.showinfo("Detectado", "Entrada binaria cargada")
            return

        # 2) Si parece ASM -> ensamblar
        try:
            if is_asm_text(code):
                result = self.assembler.assemble(code)
                self.loaded_binary = result['binary']
                self.code_text.delete('1.0', tk.END)
                for instr in self.loaded_binary:
                    self.code_text.insert(tk.END, instr + '\n')
                self.status_var.set(f"Ensamblado exitoso: {len(self.loaded_binary)} instrucciones")
                messagebox.showinfo("Éxito", f"Ensamblado exitoso\n{len(self.loaded_binary)} instrucciones generadas")
                return
        except Exception as e:
            messagebox.showerror("Error de ensamblado", str(e))
            self.status_var.set("Error de ensamblado")
            return

        # 3) Intentar compilar código de alto nivel con el nuevo Compiler
        try:
            result = self.compiler.compile(code)
            asm_code = result['asm']
            
            # Ensamblar el código ASM generado
            asm_result = self.assembler.assemble(asm_code)
            self.loaded_binary = asm_result['binary']
            
            self.code_text.delete('1.0', tk.END)
            for instr in self.loaded_binary:
                self.code_text.insert(tk.END, instr + '\n')
            
            self.status_var.set(f"Compilado+Ensamblado: {len(self.loaded_binary)} instrucciones")
            messagebox.showinfo("Éxito", f"Código compilado y ensamblado\n{len(self.loaded_binary)} instrucciones generadas")
            return
        except Exception as e:
            messagebox.showerror("Error de compilación", f"No se pudo compilar: {e}")
            self.status_var.set("Error de compilación")
    
    def _abrir_ventana_compilacion(self):
        """Abre la ventana de compilación de 3 paneles."""
        from .ventana_compilacion import VentanaCompilacion
        ventana = VentanaCompilacion(self, self.vm)
        ventana.grab_set()  # Modal
    
    def _desensamblar_codigo(self):
        """Desensambla el código binario."""
        code = self.code_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para desensamblar")
            return
        
        try:
            lines = [line.strip() for line in code.split('\n') if line.strip()]
            disassembled = self.assembler.disassemble(lines)
            
            self.code_text.delete('1.0', tk.END)
            for line in disassembled:
                self.code_text.insert(tk.END, line + '\n')
            
            self.code_mode.set("asm")
            self.status_var.set("Desensamblado exitoso")
        
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _enlazar_modulos(self):
        """Abre diálogo para enlazar múltiples módulos."""
        filepaths = filedialog.askopenfilenames(
            title="Seleccionar módulos para enlazar",
            filetypes=[("Archivos BIN/JSON", "*.bin *.json"), ("Todos", "*.*")]
        )
        
        if not filepaths:
            return
        
        try:
            self.linker.reset()
            for filepath in filepaths:
                self.linker.load_module_from_file(filepath)
            
            result = self.linker.link()
            self.loaded_binary = result['binary']
            
            # Mostrar en editor
            self.code_text.delete('1.0', tk.END)
            for instr in self.loaded_binary:
                self.code_text.insert(tk.END, instr + '\n')
            
            self.status_var.set(f"Enlazado exitoso: {len(self.loaded_binary)} instrucciones")
            messagebox.showinfo("Éxito", f"Enlazado de {len(filepaths)} módulos exitoso")
        
        except Exception as e:
            messagebox.showerror("Error de enlazado", str(e))
    
    def _cargar_a_vm(self):
        """Carga el código binario a la máquina virtual."""
        code = self.code_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para cargar")
            return
        
        try:
            # Procesar líneas
            lines = [line.strip() for line in code.split('\n') if line.strip()]
            
            # Validar que sean líneas binarias (1..64 bits)
            for i, line in enumerate(lines):
                if not (1 <= len(line) <= 64) or not all(c in '01' for c in line):
                    raise ValueError(f"Línea {i+1}: instrucción inválida (debe ser 1..64 bits binarios)")

            # Leer dirección de guardado (hex). Si está vacía, usar la dirección por defecto de la VM
            addr_text = getattr(self, 'save_addr_entry', None)
            if addr_text:
                addr_text = self.save_addr_entry.get().strip()
            else:
                addr_text = ''

            try:
                start_addr = int(addr_text, 16) if addr_text else None
            except Exception:
                messagebox.showerror("Error", "Dirección de guardado inválida (usar formato hex, p. ej. 30000)")
                return

            self.loaded_binary = lines
            # Cargar sin forzar PC (el usuario decidirá desde dónde ejecutar)
            self.vm.load_program(lines, start_address=start_addr, set_pc=False)
            self._actualizar_vista()
            
            addr_info = getattr(self.vm, 'last_loaded_address', None)
            addr_str = hex(addr_info) if addr_info is not None else 'desconocida'
            self.status_var.set(f"Cargado: {len(lines)} instrucciones en memoria en {addr_str}")
            messagebox.showinfo("Éxito", f"{len(lines)} instrucciones cargadas en la VM en {addr_str}")
        
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error al cargar código")
    
    def _ejecutar(self):
        """Ejecuta el programa completo."""
        if not self.loaded_binary:
            messagebox.showwarning("Advertencia", "Primero cargue un programa")
            return
        
        try:
            self.status_var.set("Ejecutando...")
            self.update()
            
            self.vm.step_mode = False
            self.vm.run(max_steps=100000)  # Límite de seguridad
            
            self._actualizar_vista()
            self.status_var.set("Ejecución completada")
            messagebox.showinfo("Ejecución", "Programa terminado")
        
        except Exception as e:
            messagebox.showerror("Error de ejecución", str(e))
            self.status_var.set("Error de ejecución")

    def _ejecutar_desde_direccion(self):
        """Carga (si es necesario), fija PC y ejecuta desde la dirección indicada por 'Ejecutar desde' (hex)."""
        # Si hay binario en editor y no lo hemos cargado todavía, intentar cargarlo
        code = self.code_text.get('1.0', tk.END).strip()
        lines = [l.strip() for l in code.splitlines() if l.strip()]

        if lines and all(set(l).issubset({'0', '1'}) for l in lines):
            # intentar cargar utilizando la dirección de guardado indicada
            addr_text = self.save_addr_entry.get().strip() if hasattr(self, 'save_addr_entry') else ''
            try:
                start_addr = int(addr_text, 16) if addr_text else None
            except Exception:
                messagebox.showerror("Error", "Dirección de guardado inválida (usar hex)")
                return
            try:
                self.vm.load_program(lines, start_address=start_addr, set_pc=False)
                self.loaded_binary = lines
            except Exception as e:
                messagebox.showerror("Error al cargar", str(e))
                return

        # Fijar PC al valor de "Ejecutar desde" si se indicó
        run_text = self.run_addr_entry.get().strip() if hasattr(self, 'run_addr_entry') else ''
        try:
            if run_text:
                run_addr = int(run_text, 16)
                self.vm.cpu.PC = run_addr
            else:
                # si no se indicó, usar la última dirección cargada o dejar PC actual
                if hasattr(self.vm, 'last_loaded_address') and self.vm.last_loaded_address is not None:
                    self.vm.cpu.PC = self.vm.last_loaded_address
        except Exception:
            messagebox.showerror("Error", "Dirección de ejecución inválida (usar hex)")
            return

        # Ejecutar
        try:
            self.status_var.set("Ejecutando desde dirección...")
            self.update()
            self.vm.step_mode = False
            self.vm.run(max_steps=100000)
            self._actualizar_vista()
            self.status_var.set("Ejecución completada")
            messagebox.showinfo("Ejecución", f"Programa ejecutado desde {hex(self.vm.cpu.PC)}")
        except Exception as e:
            messagebox.showerror("Error de ejecución", str(e))
            self.status_var.set("Error de ejecución")
    
    def _iniciar_paso(self):
        """Inicia la ejecución paso a paso desde la dirección especificada.
        
        Workflow:
        1. Lee la dirección de inicio del campo de texto (hex)
        2. Carga el programa binario en memoria (si hay código en el editor)
        3. Establece el PC a la dirección de inicio
        4. Ejecuta el primer paso
        """
        # Leer dirección de inicio
        addr_text = self.step_addr_entry.get().strip()
        try:
            start_addr = int(addr_text, 16)
        except Exception:
            messagebox.showerror("Error", "Dirección de inicio inválida (usar formato hex, ej: 30000)")
            return
        
        # Verificar si hay código para cargar
        code = self.code_text.get('1.0', tk.END).strip()
        lines = [l.strip() for l in code.splitlines() if l.strip()]
        
        if lines and all(set(l).issubset({'0', '1'}) for l in lines):
            # Cargar el programa en la dirección especificada
            try:
                self.vm.load_program(lines, start_address=start_addr, set_pc=True)
                self.loaded_binary = lines
                self._escribir_terminal(f"[INIT] Cargado {len(lines)} instrucciones en {hex(start_addr)}\n")
            except Exception as e:
                messagebox.showerror("Error al cargar", str(e))
                return
        else:
            # Solo establecer PC sin cargar
            self.vm.cpu.PC = start_addr
        
        # Ejecutar primer paso
        self._paso()
        self.status_var.set(f"Paso a paso iniciado desde {hex(start_addr)}")
    
    def _paso(self):
        """Ejecuta una sola instrucción y actualiza automáticamente la vista.
        
        Workflow:
        1. Ejecuta la instrucción en PC
        2. Obtiene la instrucción desensamblada
        3. Imprime la instrucción ejecutada con su tipo en la terminal
        4. Actualiza todos los paneles (registros, memoria, flags)
        """
        try:
            # Guardar PC actual antes de ejecutar
            pc_before = self.vm.cpu.PC
            
            # Ejecutar un paso
            if self.vm.step():
                # Obtener la instrucción que se acaba de ejecutar
                try:
                    instr_bin = self.vm.memory.read(pc_before)
                    instr_bin_str = format(instr_bin, '064b')
                    
                    # Identificar tipo de instrucción por longitud de opcode
                    instr_type = self._identify_instruction_type(instr_bin_str)
                    
                    # Desensamblar la instrucción
                    disasm = self.assembler.disassemble([instr_bin_str])
                    instr_text = disasm[0] if disasm else instr_bin_str
                    
                    # Imprimir en terminal con tipo de instrucción
                    self._escribir_terminal(f"[EXEC @ {hex(pc_before)}] [{instr_type}] {instr_text}\n")
                except Exception as e:
                    # Si falla el desensamblado, solo mostrar dirección
                    self._escribir_terminal(f"[EXEC @ {hex(pc_before)}]\n")
                
                # Actualizar toda la vista automáticamente
                self._actualizar_vista()
                self.status_var.set(f"Paso ejecutado - PC: {hex(self.vm.cpu.PC)}")
            else:
                self.status_var.set("Ejecución terminada")
                self._escribir_terminal("[HALT] Programa terminado\n")
        
        except Exception as e:
            error_msg = f"Error en paso: {str(e)}"
            messagebox.showerror("Error", error_msg)
            self._escribir_terminal(f"[ERROR] {error_msg}\n")
            self.status_var.set("Error en paso")
    
    def _reiniciar(self):
        """Reinicia la máquina virtual y limpia la terminal."""
        self.vm.reset()
        if self.loaded_binary:
            # Intentar recargar en la misma dirección donde se cargó originalmente
            start_addr = getattr(self.vm, 'last_loaded_address', None)
            try:
                self.vm.load_program(self.loaded_binary, start_address=start_addr, set_pc=False)
            except Exception:
                # Fallback: cargar en dirección por defecto
                self.vm.load_program(self.loaded_binary, set_pc=False)
        self._actualizar_vista()
        self._limpiar_terminal()
        self.status_var.set("Máquina reiniciada")
    
    def _actualizar_vista(self):
        """Actualiza toda la interfaz con el estado actual de la VM."""
        state = self.vm.get_state()
        cpu = state['cpu']
        
        # Actualizar registros
        self.reg_tree.delete(*self.reg_tree.get_children())
        
        # Registros especiales primero
        special = [
            (0, "PC", cpu['PC']),
            (1, "SP", cpu['SP']),
            (2, "FP", cpu['FP']),
            (3, "ESTADO", cpu['ESTADO'])
        ]
        
        # Formato seleccionado para mostrar registros
        reg_fmt = getattr(self, 'reg_format', None)
        fmt = reg_fmt.get() if reg_fmt else 'hex'

        for i, name, value in special:
            if fmt == 'hex':
                val_str = f"0x{value:016X}"
            elif fmt == 'bin':
                val_str = f"{value:064b}"
            else:
                val_str = str(value)

            item = self.reg_tree.insert('', tk.END, values=(name, val_str))
            if name == 'PC':
                self.reg_tree.selection_set(item)
                self.reg_tree.see(item)
        
        # Resto de registros
        for i in range(4, 32):
            value = cpu['registers'][i]
            if fmt == 'hex':
                val_str = f"0x{value:016X}"
            elif fmt == 'bin':
                val_str = f"{value:064b}"
            else:
                val_str = str(value)
            self.reg_tree.insert('', tk.END, values=(f"R{i}", val_str))
        
        # Actualizar banderas
        flags = cpu['flags']
        self.flag_labels['Zero'].config(
            text=f"Z: {int(flags['zero'])}",
            bg='#00ff00' if flags['zero'] else '#cccccc'
        )
        self.flag_labels['Positive'].config(
            text=f"P: {int(flags['positive'])}",
            bg='#00ff00' if flags['positive'] else '#cccccc'
        )
        self.flag_labels['Negative'].config(
            text=f"N: {int(flags['negative'])}",
            bg='#00ff00' if flags['negative'] else '#cccccc'
        )
        self.flag_labels['Overflow'].config(
            text=f"O: {int(flags['overflow'])}",
            bg='#00ff00' if flags['overflow'] else '#cccccc'
        )
        
        # Actualizar memoria si es necesario
        # self._mostrar_memoria()
    
    def _mostrar_memoria(self):
        """Muestra el contenido de la memoria."""
        try:
            start = int(self.mem_addr.get(), 16)
            count = int(self.mem_count.get())
            fmt = self.mem_format.get()
            
            self.mem_text.delete('1.0', tk.END)
            
            for i in range(count):
                addr = start + i
                if addr >= len(self.vm.memory.memory):
                    break
                
                value = self.vm.memory.read(addr)
                region = self.vm.memory.get_region_name(addr)
                
                if fmt == 'hex':
                    val_str = f"0x{value:016X}"
                elif fmt == 'bin':
                    val_str = f"{value:064b}"
                else:
                    val_str = str(value)
                
                line = f"{addr:08X} [{region:5s}]: {val_str}\n"
                self.mem_text.insert(tk.END, line)
        
        except Exception as e:
            messagebox.showerror("Error", f"Error mostrando memoria: {e}")
    
    def _cambiar_region(self, event=None):
        """Cambia la dirección inicial según la región seleccionada."""
        region = self.mem_region.get()
        regions = {
            'STACK': '0',
            'DATA': '10000',
            'I/O': '20000',
            'CODE': '30000'
        }
        if region in regions:
            self.mem_addr.delete(0, tk.END)
            self.mem_addr.insert(0, regions[region])
    
    def _enviar_entrada(self):
        """Envía entrada al programa."""
        entrada = self.io_input_entry.get().strip()
        if not entrada:
            return
        
        try:
            # Intentar parsear como número
            if entrada.startswith('0x'):
                value = int(entrada, 16)
            else:
                value = int(entrada)
            
            self.vm.send_input(value)
            self._escribir_terminal(f">>> Entrada enviada: {value}\n", 'input')
            self.io_input_entry.delete(0, tk.END)
        
        except ValueError:
            messagebox.showerror("Error", "Entrada inválida (debe ser un número)")

    def _guardar_binario_desde_direccion(self):
        """Guarda el código binario del editor directamente en la memoria de la VM.
        
        Workflow:
        1. Lee el código binario del editor
        2. Lee la dirección de inicio del campo "Dirección de inicio"
        3. Escribe cada instrucción en memoria consecutivamente
        4. Muestra confirmación en la barra de estado
        """
        # Obtener código del editor
        code = self.code_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para guardar en memoria")
            return
        
        # Validar que sea binario
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        for i, line in enumerate(lines):
            if not all(c in '01' for c in line):
                messagebox.showerror("Error", f"Línea {i+1} no es binaria válida")
                return
        
        # Leer dirección desde el campo de ejecución paso a paso
        addr_text = self.step_addr_entry.get().strip() if hasattr(self, 'step_addr_entry') else ''
        try:
            start_addr = int(addr_text, 16) if addr_text else self.vm.memory.CODE_START
        except Exception:
            messagebox.showerror("Error", "Dirección de inicio inválida (usar formato hex, ej: 30000)")
            return
        
        # Guardar en memoria
        try:
            current_addr = start_addr
            for line in lines:
                # Convertir string binario a entero
                instr_value = int(line, 2)
                self.vm.memory.write(current_addr, instr_value)
                current_addr += 1
            
            self.loaded_binary = lines
            self._actualizar_vista()
            
            end_addr = current_addr - 1
            self.status_var.set(f"Guardado en memoria: {len(lines)} instrucciones ({hex(start_addr)} - {hex(end_addr)})")
            
        except Exception as e:
            messagebox.showerror("Error al guardar", f"No se pudo guardar en memoria: {str(e)}")
    
    def _identify_instruction_type(self, binary_instr):
        """Identifica el tipo de formato de una instrucción binaria de 64 bits.
        
        Args:
            binary_instr (str): Instrucción binaria de 64 bits
            
        Returns:
            str: Tipo de formato (Format C, Format RR, Format R, Format J, Format I, Format II)
        """
        # El tipo se identifica por la longitud del opcode
        # Intentamos identificar comparando con los opcodes conocidos
        
        # Format C: 64 bits de opcode
        opcode_64 = binary_instr[:64]
        if opcode_64 in self.assembler.opcodes.get('64', []):
            return "Format C"
        
        # Format RR: 59 bits de opcode
        opcode_59 = binary_instr[:59]
        if opcode_59 in self.assembler.opcodes.get('59', []):
            return "Format RR"
        
        # Format R: 54 bits de opcode
        opcode_54 = binary_instr[:54]
        if opcode_54 in self.assembler.opcodes.get('54', []):
            return "Format R"
        
        # Format J: 40 bits de opcode
        opcode_40 = binary_instr[:40]
        if opcode_40 in self.assembler.opcodes.get('40', []):
            return "Format J"
        
        # Format I: 35 bits de opcode
        opcode_35 = binary_instr[:35]
        if opcode_35 in self.assembler.opcodes.get('35', []):
            return "Format I"
        
        # Format II: 27 bits de opcode
        opcode_27 = binary_instr[:27]
        if opcode_27 in self.assembler.opcodes.get('27', []):
            return "Format II"
        
        return "Unknown"
    
    def _limpiar_terminal(self):
        """Limpia el terminal de E/S."""
        self.io_output.config(state=tk.NORMAL)
        self.io_output.delete('1.0', tk.END)
        self.io_output.config(state=tk.DISABLED)
        self.vm.clear_output()
    
    def _escribir_terminal(self, text, tag='output'):
        """Escribe en el terminal de E/S."""
        self.io_output.config(state=tk.NORMAL)
        self.io_output.insert(tk.END, text)
        self.io_output.see(tk.END)
        self.io_output.config(state=tk.DISABLED)
    
    def _io_output_callback(self, value):
        """Callback para salida de E/S."""
        # Convertir valor a ASCII si es posible
        try:
            if 32 <= value <= 126:
                char = chr(value)
                self._escribir_terminal(char, 'output')
            else:
                self._escribir_terminal(f"[{value}] ", 'output')
        except:
            self._escribir_terminal(f"0x{value:X} ", 'output')

    def _io_notify_callback(self, address, value):
        """
        Callback para notificaciones provenientes de la VM (p.ej. escrituras en memoria).
        Muestra en la terminal E/S qué valor se guardó y en qué dirección.
        """
        try:
            region = self.vm.memory.get_region_name(address)
            msg = f"[STORE] Guardado {value} (decimal) en 0x{address:06X} [{region}]\n"
            self._escribir_terminal(msg, 'notify')
        except Exception as e:
            # Si algo falla, escribir un mensaje genérico
            try:
                self._escribir_terminal(f"[STORE] Guardado {value} en {address}\n", 'notify')
            except Exception:
                pass
    
    def _mostrar_acerca_de(self):
        """Muestra información sobre el emulador."""
        info = """
Computador 2.0 - Emulador
Versión 1.0

Emulador de arquitectura de 64 bits
con 32 registros y memoria segmentada.

Características:
• CPU de 64 bits
• 32 registros de propósito general
• Memoria segmentada (1MB)
• Soporte para E/S
• Ensamblador integrado
• Enlazador-cargador

Desarrollado para el curso de
Lenguajes de Programación
        """
        messagebox.showinfo("Acerca de", info)


def main():
    """Función principal."""
    app = EmuladorGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
