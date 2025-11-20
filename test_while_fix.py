"""
Test para verificar la corrección del compilador de while loops.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from models.Compiler import Compiler
from models.Assembler import Assembler
from models.VirtualMachine import VirtualMachine

def test_while_compilation():
    """Verifica que el while se compile correctamente sin sobrescribir variables."""
    print("\n=== Test: Compilación de While ===")
    
    code = """
    int main() {
        int contador;
        int suma;
        
        contador = 0;
        suma = 0;
        
        while (contador < 10) {
            suma = suma + contador;
            contador = contador + 1;
        }
        
        return suma;
    }
    """
    
    compiler = Compiler()
    result = compiler.compile(code)
    asm = result['asm']
    
    print("Código ASM generado:")
    print(asm)
    print()
    
    # Verificar que no hay instrucciones problemáticas
    lines = asm.split('\n')
    
    # Buscar el patrón problemático: después de COMP, no debería haber ICARGA al mismo registro
    issues = []
    for i in range(len(lines) - 1):
        line = lines[i].strip()
        next_line = lines[i+1].strip()
        
        if 'COMP' in line and 'ICARGA' in next_line:
            # Extraer registros
            comp_parts = line.split()
            if len(comp_parts) >= 2:
                comp_reg1 = comp_parts[1].rstrip(',')
                
                icarga_parts = next_line.split()
                if len(icarga_parts) >= 2:
                    icarga_reg = icarga_parts[1].rstrip(',')
                    
                    if comp_reg1 == icarga_reg:
                        issues.append(f"Línea {i+1}-{i+2}: COMP sobrescribe operando")
                        print(f"  ⚠ Problema encontrado:")
                        print(f"    {line}")
                        print(f"    {next_line}")
    
    if not issues:
        print("✓ CORRECTO: No hay sobrescritura de operandos en comparaciones")
        return True
    else:
        print(f"✗ ERROR: {len(issues)} problemas encontrados")
        return False

def test_while_execution():
    """Ejecuta el while y verifica el resultado."""
    print("\n=== Test: Ejecución de While ===")
    
    code = """
    int main() {
        int contador;
        int suma;
        
        contador = 0;
        suma = 0;
        
        while (contador < 10) {
            suma = suma + contador;
            contador = contador + 1;
        }
        
        return suma;
    }
    """
    
    compiler = Compiler()
    result = compiler.compile(code)
    asm = result['asm']
    
    assembler = Assembler()
    asm_result = assembler.assemble(asm)
    binary = asm_result['binary']
    
    print(f"Ensamblado: {len(binary)} instrucciones")
    
    # Ejecutar
    vm = VirtualMachine()
    vm.load_program(binary, start_address=0x30000, set_pc=True)
    
    steps = 0
    max_steps = 500
    while steps < max_steps and vm.step():
        steps += 1
    
    print(f"Pasos ejecutados: {steps}")
    
    # Verificar resultado: suma de 0+1+2+...+9 = 45
    result_r4 = vm.cpu.registers[4]
    result_mem = vm.memory.read(65536)
    
    expected = sum(range(10))  # 0+1+2+...+9 = 45
    
    print(f"R4 (resultado): {result_r4}")
    print(f"Memoria[65536]: {result_mem}")
    print(f"Esperado: {expected}")
    
    if result_r4 == expected and result_mem == expected:
        print(f"✓ CORRECTO: while calcula suma correctamente ({expected})")
        return True
    else:
        print(f"✗ ERROR: Esperado {expected}, obtenido R4={result_r4}, Mem={result_mem}")
        return False

def test_entrada_salida_assembly():
    """Verifica que el ejemplo de entrada/salida se ensambla correctamente."""
    print("\n=== Test: Ensamblado de Entrada/Salida ===")
    
    with open('ejemplos/04_entrada_salida.asm', 'r', encoding='utf-8') as f:
        code = f.read()
    
    assembler = Assembler()
    
    try:
        result = assembler.assemble(code)
        binary = result['binary']
        print(f"✓ CORRECTO: Ensamblado exitoso ({len(binary)} instrucciones)")
        return True
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False

if __name__ == '__main__':
    results = []
    
    results.append(test_while_compilation())
    results.append(test_while_execution())
    results.append(test_entrada_salida_assembly())
    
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
