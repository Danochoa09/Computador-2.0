"""
Test específico para el ejemplo de factorial.
Verifica que calcule correctamente diferentes valores.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models.Assembler import Assembler
from models.VirtualMachine import VirtualMachine

def test_factorial_value(n, expected):
    """Prueba factorial con un valor específico."""
    print(f"\n=== Probando Factorial({n}) ===")
    print(f"Esperado: {expected}")
    
    # Cargar y modificar el código para usar el valor N
    with open('ejemplos/03_factorial.asm', 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Reemplazar la línea ICARGA R4, X con el nuevo valor
    lines = code.split('\n')
    modified = []
    for line in lines:
        if 'ICARGA R4' in line and '; N = ' in line:
            modified.append(f"ICARGA R4, {n}       ; N = {n} (calcular {n}!)")
        else:
            modified.append(line)
    
    code = '\n'.join(modified)
    
    # Ensamblar
    assembler = Assembler()
    result = assembler.assemble(code)
    binary = result['binary']
    
    # Ejecutar
    vm = VirtualMachine()
    vm.load_program(binary, start_address=0x30000, set_pc=True)
    
    # Ejecutar con límite
    steps = 0
    max_steps = 1000
    while steps < max_steps and vm.step():
        steps += 1
    
    # Verificar resultado en R5
    result_value = vm.cpu.registers[5]
    
    print(f"Pasos ejecutados: {steps}")
    print(f"R4 (N): {vm.cpu.registers[4]}")
    print(f"R5 (resultado): {result_value}")
    print(f"R6 (contador): {vm.cpu.registers[6]}")
    
    # Verificar también en memoria
    mem_value = vm.memory.read(65536)
    print(f"Memoria[65536]: {mem_value}")
    
    if result_value == expected and mem_value == expected:
        print(f"✓ CORRECTO: {n}! = {result_value}")
        return True
    else:
        print(f"✗ ERROR: Esperado {expected}, obtenido R5={result_value}, Mem={mem_value}")
        return False

if __name__ == '__main__':
    # Valores conocidos de factorial
    test_cases = [
        (0, 1),      # 0! = 1
        (1, 1),      # 1! = 1
        (2, 2),      # 2! = 2
        (3, 6),      # 3! = 6
        (4, 24),     # 4! = 24
        (5, 120),    # 5! = 120
        (6, 720),    # 6! = 720
        (7, 5040),   # 7! = 5040
    ]
    
    results = []
    for n, expected in test_cases:
        results.append(test_factorial_value(n, expected))
    
    print("\n" + "="*60)
    print("RESUMEN")
    print("="*60)
    passed = sum(results)
    total = len(results)
    print(f"Tests pasados: {passed}/{total}")
    
    if all(results):
        print("✓ TODOS LOS TESTS PASARON")
        sys.exit(0)
    else:
        print("✗ ALGUNOS TESTS FALLARON")
        sys.exit(1)
