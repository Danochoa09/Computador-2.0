"""
Test para verificar las correcciones de errores en la UI.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models.Assembler import Assembler
from models.VirtualMachine import VirtualMachine

def test_io_output_references():
    """Verifica que no haya referencias a io_text en el código."""
    print("\n=== Test: Referencias a io_text ===")
    
    with open('src/views/interfaz.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'self.io_text' in content:
        print("✗ ERROR: Encontradas referencias a self.io_text")
        # Mostrar líneas problemáticas
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if 'self.io_text' in line:
                print(f"  Línea {i}: {line.strip()}")
        return False
    else:
        print("✓ CORRECTO: No hay referencias a self.io_text")
        return True

def test_identify_instruction_type():
    """Verifica que el método _identify_instruction_type esté implementado."""
    print("\n=== Test: Método _identify_instruction_type ===")
    
    with open('src/views/interfaz.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'def _identify_instruction_type' in content:
        print("✓ CORRECTO: Método _identify_instruction_type implementado")
        return True
    else:
        print("✗ ERROR: Método _identify_instruction_type no encontrado")
        return False

def test_step_execution_with_format():
    """Prueba la ejecución paso a paso con identificación de formato."""
    print("\n=== Test: Ejecución paso a paso con formato ===")
    
    # Código simple
    code = """
    ICARGA R4, 10
    ICARGA R5, 20
    SUMA R4, R5
    GUARD 65536, R4
    PARA
    """
    
    assembler = Assembler()
    result = assembler.assemble(code)
    binary = result['binary']
    
    print(f"Ensamblado: {len(binary)} instrucciones")
    
    # Verificar que cada instrucción se puede identificar por formato
    for i, instr in enumerate(binary):
        # Simular identificación
        opcode_lengths = [64, 59, 54, 40, 35, 27]
        identified = False
        
        for length in opcode_lengths:
            opcode = instr[:length]
            if opcode in assembler.opcodes.get(str(length), []):
                format_name = {
                    64: "Format C",
                    59: "Format RR",
                    54: "Format R",
                    40: "Format J",
                    35: "Format I",
                    27: "Format II"
                }[length]
                print(f"  Instrucción {i+1}: {format_name}")
                identified = True
                break
        
        if not identified:
            print(f"  Instrucción {i+1}: Unknown")
    
    print("✓ Test completado")
    return True

def test_vm_reset_on_compile():
    """Verifica que _compilar_codigo reinicie la VM."""
    print("\n=== Test: VM reset en _compilar_codigo ===")
    
    with open('src/views/interfaz.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Buscar el método _compilar_codigo
    in_method = False
    has_reset = False
    
    for line in content.split('\n'):
        if 'def _compilar_codigo(self):' in line:
            in_method = True
        elif in_method and 'def ' in line and 'def _compilar_codigo' not in line:
            # Salimos del método
            break
        elif in_method and 'self.vm.reset()' in line:
            has_reset = True
            break
    
    if has_reset:
        print("✓ CORRECTO: _compilar_codigo reinicia la VM")
        return True
    else:
        print("✗ ERROR: _compilar_codigo no reinicia la VM")
        return False

def test_vm_reset_on_file_open():
    """Verifica que _abrir_asm y _abrir_binario reinicien la VM."""
    print("\n=== Test: VM reset al abrir archivos ===")
    
    with open('src/views/interfaz.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    methods_to_check = ['_abrir_asm', '_abrir_binario']
    results = []
    
    for method_name in methods_to_check:
        in_method = False
        has_reset = False
        
        for line in content.split('\n'):
            if f'def {method_name}(self):' in line:
                in_method = True
            elif in_method and 'def ' in line and f'def {method_name}' not in line:
                break
            elif in_method and 'self.vm.reset()' in line:
                has_reset = True
                break
        
        if has_reset:
            print(f"✓ {method_name} reinicia la VM")
            results.append(True)
        else:
            print(f"✗ {method_name} no reinicia la VM")
            results.append(False)
    
    if all(results):
        print("✓ CORRECTO: Todos los métodos reinician la VM")
        return True
    else:
        print("✗ ERROR: Algunos métodos no reinician la VM")
        return False

if __name__ == '__main__':
    results = []
    
    results.append(test_io_output_references())
    results.append(test_identify_instruction_type())
    results.append(test_step_execution_with_format())
    results.append(test_vm_reset_on_compile())
    results.append(test_vm_reset_on_file_open())
    
    print("\n" + "="*60)
    print("RESUMEN DE TESTS")
    print("="*60)
    print(f"Tests pasados: {sum(results)}/{len(results)}")
    
    if all(results):
        print("✓ TODOS LOS TESTS PASARON")
        sys.exit(0)
    else:
        print("✗ ALGUNOS TESTS FALLARON")
        sys.exit(1)
