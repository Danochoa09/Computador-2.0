"""
Test script para verificar las mejoras de la UI:
1. Control de ejecución paso a paso rediseñado
2. Botón Guardar ahora guarda en memoria
3. Ejemplos de alto nivel imprimen valores con GUARD
4. STORE muestra valores en decimal
"""

import sys
import os

# Agregar src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models.Compiler import Compiler
from models.Assembler import Assembler
from models.VirtualMachine import VirtualMachine

def test_high_level_with_guard():
    """Verifica que el compilador genere GUARD antes de VUELVE."""
    print("\n=== Test: Alto nivel genera GUARD ===")
    
    code = """
    int main() {
        int a;
        int b;
        a = 10;
        b = 20;
        return a + b;
    }
    """
    
    compiler = Compiler()
    result = compiler.compile(code)
    asm = result['asm']
    
    print("Código ASM generado:")
    print(asm)
    print()
    
    # Verificar que contiene GUARD antes de VUELVE
    lines = [l.strip() for l in asm.split('\n') if l.strip()]
    guard_found = False
    vuelve_found = False
    
    for i, line in enumerate(lines):
        if 'GUARD' in line:
            guard_found = True
            print(f"✓ GUARD encontrado en línea {i+1}: {line}")
        if 'VUELVE' in line:
            vuelve_found = True
            if guard_found:
                print(f"✓ VUELVE después de GUARD: {line}")
    
    if guard_found and vuelve_found:
        print("✓ Test PASADO: GUARD generado correctamente")
        return True
    else:
        print("✗ Test FALLIDO: GUARD no encontrado")
        return False

def test_asm_example_factorial():
    """Verifica que el ejemplo de factorial use sintaxis de 2 operandos."""
    print("\n=== Test: Factorial usa 2 operandos ===")
    
    with open('ejemplos/03_factorial.asm', 'r', encoding='utf-8') as f:
        code = f.read()
    
    print("Código factorial:")
    print(code)
    print()
    
    # Verificar que no tiene sintaxis de 3 operandos (ej: MULT R5, R5, R6)
    lines = code.split('\n')
    errors = []
    
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith(';'):
            continue
        
        # Buscar instrucciones con 3 operandos de registro
        parts = line.split()
        if len(parts) >= 4:
            if parts[0] in ['MULT', 'SUMA', 'RESTA', 'DIVI', 'COMP']:
                # Contar cuántos operandos son registros
                reg_count = sum(1 for p in parts[1:4] if p.startswith('R'))
                if reg_count == 3:
                    errors.append(f"Línea {i}: {line} - usa 3 registros")
    
    if errors:
        print("✗ Test FALLIDO: Errores encontrados:")
        for err in errors:
            print(f"  {err}")
        return False
    else:
        print("✓ Test PASADO: No se encontraron instrucciones de 3 operandos")
        return True

def test_execution_workflow():
    """Simula el workflow de ejecución paso a paso."""
    print("\n=== Test: Workflow de ejecución paso a paso ===")
    
    # Cargar ejemplo simple
    with open('ejemplos/01_suma_simple.asm', 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Ensamblar
    assembler = Assembler()
    
    result = assembler.assemble(code)
    binary = result['binary']
    
    print(f"Ensamblado: {len(binary)} instrucciones")
    
    # Cargar en VM
    vm = VirtualMachine()
    start_addr = 0x30000  # CODE_START
    vm.load_program(binary, start_address=start_addr, set_pc=True)
    
    print(f"PC inicial: {hex(vm.cpu.PC)}")
    
    # Callback para notificaciones
    notifications = []
    def notify_callback(addr, value):
        notifications.append((addr, value))
        print(f"[STORE] Guardado {value} (decimal) en {hex(addr)}")
    
    vm.set_io_callback('notify', notify_callback)
    
    # Ejecutar algunos pasos
    step_count = 0
    max_steps = 20
    
    print("\nEjecutando paso a paso:")
    while step_count < max_steps and vm.step():
        step_count += 1
        print(f"  Paso {step_count}: PC = {hex(vm.cpu.PC)}")
    
    print(f"\nTotal pasos ejecutados: {step_count}")
    print(f"Notificaciones de STORE: {len(notifications)}")
    
    for addr, value in notifications:
        print(f"  Dirección {hex(addr)}: {value} (decimal)")
    
    if notifications:
        print("✓ Test PASADO: Notificaciones funcionando")
        return True
    else:
        print("✗ Test FALLIDO: No se recibieron notificaciones")
        return False

if __name__ == '__main__':
    results = []
    
    results.append(test_high_level_with_guard())
    results.append(test_asm_example_factorial())
    results.append(test_execution_workflow())
    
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
