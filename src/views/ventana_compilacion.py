"""
Ventana de Compilación y Ensamblado para Computador 2.0
Muestra tres paneles:
1. Código de Alto Nivel
2. Código Assembler (generado)
3. Código Relocalizable (código máquina)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from pathlib import Path

from ..models.Compiler import Compiler
from ..models.Assembler import Assembler
from ..models.LinkerLoader import LinkerLoader


class VentanaCompilacion(tk.Toplevel):
    """Ventana de compilación con 3 paneles."""
    
    def __init__(self, parent, vm=None):
        """
        Inicializa la ventana de compilación.
        
        Args:
            parent: Ventana padre
            vm: Referencia a la máquina virtual (para cargar código)
        """
        super().__init__(parent)
        self.title("Compilación y Ensamblado")
        self.geometry("1600x900")
        self.configure(bg='#f0f0f0')
        
        self.vm = vm
        self.compiler = Compiler()
        self.assembler = Assembler()
        self.linker = LinkerLoader()
        
        self.tokens = []
        self.asm_code = ""
        self.binary_code = []
        
        self._crear_interfaz()
    
    def _crear_interfaz(self):
        """Crea la interfaz de tres columnas."""
        main_frame = tk.Frame(self, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configurar grid de 3 columnas
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Panel 1: Código de Alto Nivel
        self._crear_panel_alto_nivel(main_frame)
        
        # Panel 2: Código Assembler
        self._crear_panel_assembler(main_frame)
        
        # Panel 3: Código Relocalizable
        self._crear_panel_relocalizable(main_frame)
        
        # Barra de estado
        self.status_var = tk.StringVar(value="Listo")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _crear_panel_alto_nivel(self, parent):
        """Crea el panel de código de alto nivel."""
        frame = ttk.LabelFrame(parent, text="CÓDIGO ALTO NIVEL", padding=10)
        frame.grid(row=0, column=0, sticky="nsew", padx=5)
        
        # Editor
        self.high_level_text = scrolledtext.ScrolledText(
            frame,
            width=50,
            height=30,
            font=('Courier New', 10),
            wrap=tk.NONE
        )
        self.high_level_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Botones
        btn_frame = tk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Cargar Archivo", command=self._cargar_alto_nivel).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Compilar", command=self._compilar).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Tokens", command=self._mostrar_tokens).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Limpiar", command=lambda: self.high_level_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)
    
    def _crear_panel_assembler(self, parent):
        """Crea el panel de código assembler."""
        frame = ttk.LabelFrame(parent, text="CÓDIGO ASSEMBLER", padding=10)
        frame.grid(row=0, column=1, sticky="nsew", padx=5)
        
        # Editor
        self.assembler_text = scrolledtext.ScrolledText(
            frame,
            width=50,
            height=30,
            font=('Courier New', 10),
            wrap=tk.NONE
        )
        self.assembler_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Botones
        btn_frame = tk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Ensamblar", command=self._ensamblar).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Tokens", command=self._mostrar_tokens_asm).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Limpiar", command=lambda: self.assembler_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)
    
    def _crear_panel_relocalizable(self, parent):
        """Crea el panel de código relocalizable."""
        frame = ttk.LabelFrame(parent, text="CÓDIGO RELOCALIZABLE", padding=10)
        frame.grid(row=0, column=2, sticky="nsew", padx=5)
        
        # Editor
        self.relocalizable_text = scrolledtext.ScrolledText(
            frame,
            width=50,
            height=30,
            font=('Courier New', 9),
            wrap=tk.NONE
        )
        self.relocalizable_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Dirección de carga
        addr_frame = tk.Frame(frame)
        addr_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(addr_frame, text="Dirección carga (hex):").pack(side=tk.LEFT, padx=2)
        self.load_addr_entry = ttk.Entry(addr_frame, width=12)
        self.load_addr_entry.insert(0, "0")
        self.load_addr_entry.pack(side=tk.LEFT, padx=2)
        
        # Botones
        btn_frame = tk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Enlazar Cargar", command=self._enlazar_cargar).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Guardar BIN", command=self._guardar_binario).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Limpiar", command=lambda: self.relocalizable_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)
    
    # === Manejadores de eventos ===
    
    def _cargar_alto_nivel(self):
        """Carga un archivo de código de alto nivel."""
        filepath = filedialog.askopenfilename(
            title="Abrir código de alto nivel",
            filetypes=[("Archivos de texto", "*.txt *.c *.java"), ("Todos", "*.*")]
        )
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            self.high_level_text.delete('1.0', tk.END)
            self.high_level_text.insert('1.0', content)
            self.status_var.set(f"Cargado: {filepath}")
    
    def _compilar(self):
        """Compila el código de alto nivel a assembler."""
        code = self.high_level_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para compilar")
            return
        
        try:
            self.status_var.set("Compilando...")
            self.update()
            
            # Compilar
            result = self.compiler.compile(code)
            self.asm_code = result['asm']
            self.tokens = result['tokens']
            
            # Mostrar código ASM generado
            self.assembler_text.delete('1.0', tk.END)
            self.assembler_text.insert('1.0', self.asm_code)
            
            self.status_var.set("Compilación exitosa")
            messagebox.showinfo("Éxito", "Código compilado a ASM exitosamente")
        
        except Exception as e:
            messagebox.showerror("Error de compilación", str(e))
            self.status_var.set("Error de compilación")
    
    def _mostrar_tokens(self):
        """Muestra los tokens del análisis léxico."""
        code = self.high_level_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código para analizar")
            return
        
        try:
            tokens_text = self.compiler.get_tokens_text(code)
            
            # Crear ventana para mostrar tokens
            token_window = tk.Toplevel(self)
            token_window.title("Tokens - Análisis Léxico")
            token_window.geometry("800x600")
            
            token_text = scrolledtext.ScrolledText(token_window, font=('Courier New', 10))
            token_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            token_text.insert('1.0', tokens_text)
            token_text.config(state=tk.DISABLED)
        
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def _ensamblar(self):
        """Ensambla el código assembler a binario."""
        code = self.assembler_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código ASM para ensamblar")
            return
        
        try:
            self.status_var.set("Ensamblando...")
            self.update()
            
            # Ensamblar
            result = self.assembler.assemble(code)
            self.binary_code = result['binary']
            
            # Mostrar código binario
            self.relocalizable_text.delete('1.0', tk.END)
            for instr in self.binary_code:
                self.relocalizable_text.insert(tk.END, instr + '\n')
            
            self.status_var.set(f"Ensamblado exitoso: {len(self.binary_code)} instrucciones")
            messagebox.showinfo("Éxito", f"{len(self.binary_code)} instrucciones generadas")
        
        except Exception as e:
            messagebox.showerror("Error de ensamblado", str(e))
            self.status_var.set("Error de ensamblado")
    
    def _mostrar_tokens_asm(self):
        """Muestra los tokens/símbolos del código ASM."""
        code = self.assembler_text.get('1.0', tk.END).strip()
        if not code:
            messagebox.showwarning("Advertencia", "No hay código ASM")
            return
        
        try:
            # Preprocesar para obtener símbolos usando Preprocessor directamente
            from ..models.Preprocessor import Preprocessor
            prep = Preprocessor()
            preprocess_result = prep.preprocess(code)
            
            # Crear ventana para mostrar tabla de símbolos
            symbol_window = tk.Toplevel(self)
            symbol_window.title("Símbolos y Etiquetas - Código ASM")
            symbol_window.geometry("900x700")
            
            # Frame principal con dos secciones
            main_frame = tk.Frame(symbol_window)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Sección 1: Etiquetas
            labels_frame = ttk.LabelFrame(main_frame, text="Etiquetas", padding=10)
            labels_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
            
            labels_tree = ttk.Treeview(labels_frame, columns=("Etiqueta", "Dirección"), show='headings', height=8)
            labels_tree.heading("Etiqueta", text="Etiqueta")
            labels_tree.heading("Dirección", text="Dirección (hex)")
            labels_tree.column("Etiqueta", width=300)
            labels_tree.column("Dirección", width=200)
            labels_tree.pack(fill=tk.BOTH, expand=True)
            
            # Llenar tabla de etiquetas
            labels_dict = preprocess_result.get('labels', {})
            if labels_dict:
                for name, addr in labels_dict.items():
                    labels_tree.insert('', tk.END, values=(name, f"0x{addr:X}" if isinstance(addr, int) else str(addr)))
            else:
                labels_tree.insert('', tk.END, values=("(sin etiquetas)", "-"))
            
            # Sección 2: Símbolos
            symbols_frame = ttk.LabelFrame(main_frame, text="Símbolos (.EQU, .DATA, etc.)", padding=10)
            symbols_frame.pack(fill=tk.BOTH, expand=True)
            
            symbols_tree = ttk.Treeview(symbols_frame, columns=("Nombre", "Tipo", "Valor"), show='headings', height=8)
            symbols_tree.heading("Nombre", text="Nombre")
            symbols_tree.heading("Tipo", text="Tipo")
            symbols_tree.heading("Valor", text="Valor")
            symbols_tree.column("Nombre", width=250)
            symbols_tree.column("Tipo", width=150)
            symbols_tree.column("Valor", width=200)
            symbols_tree.pack(fill=tk.BOTH, expand=True)
            
            # Llenar tabla de símbolos
            symbols_dict = preprocess_result.get('symbols', {})
            if symbols_dict:
                for name, info in symbols_dict.items():
                    tipo = info.get('type', 'unknown')
                    valor = info.get('address', info.get('value', '-'))
                    if isinstance(valor, int):
                        valor = f"0x{valor:X}"
                    symbols_tree.insert('', tk.END, values=(name, tipo, valor))
            else:
                symbols_tree.insert('', tk.END, values=("(sin símbolos)", "-", "-"))
            
            # Info adicional
            info_label = tk.Label(symbol_window, 
                                 text=f"Total etiquetas: {len(labels_dict)} | Total símbolos: {len(symbols_dict)}",
                                 relief=tk.SUNKEN, anchor=tk.W)
            info_label.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(0, 10))
        
        except Exception as e:
            import traceback
            error_msg = f"Error: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
            messagebox.showerror("Error al analizar", error_msg)
    
    def _enlazar_cargar(self):
        """Enlaza y carga el código en la VM."""
        if not self.binary_code:
            messagebox.showwarning("Advertencia", "No hay código binario para cargar")
            return
        
        if not self.vm:
            messagebox.showerror("Error", "No hay máquina virtual disponible")
            return
        
        try:
            # Leer dirección de carga
            addr_text = self.load_addr_entry.get().strip()
            load_addr = int(addr_text, 16) if addr_text else 0
            
            # Cargar en VM
            self.vm.load_program(self.binary_code, start_address=load_addr, set_pc=True)
            
            self.status_var.set(f"Código cargado en VM en dirección {hex(load_addr)}")
            messagebox.showinfo("Éxito", f"Código cargado en la VM\nDirección: {hex(load_addr)}\nInstrucciones: {len(self.binary_code)}")
        
        except Exception as e:
            messagebox.showerror("Error al cargar", str(e))
            self.status_var.set("Error al cargar en VM")
    
    def _guardar_binario(self):
        """Guarda el código binario en un archivo."""
        if not self.binary_code:
            messagebox.showwarning("Advertencia", "No hay código binario para guardar")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Guardar código binario",
            defaultextension=".bin",
            filetypes=[("Archivos BIN", "*.bin"), ("Todos", "*.*")]
        )
        
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                for instr in self.binary_code:
                    f.write(instr + '\n')
            
            self.status_var.set(f"Guardado: {filepath}")
            messagebox.showinfo("Éxito", f"Código guardado en {filepath}")


def abrir_ventana_compilacion(parent, vm=None):
    """
    Función helper para abrir la ventana de compilación.
    
    Args:
        parent: Ventana padre
        vm: Máquina virtual (opcional)
    """
    ventana = VentanaCompilacion(parent, vm)
    ventana.grab_set()  # Modal
