#!/usr/bin/env python
"""Test GUI compile flow"""

from src.models.Compiler import Compiler
from src.models.Assembler import Assembler

code = """// Ejemplo simple de código de alto nivel
// Suma de dos números

int main() {
    int a;
    int b;
    int resultado;
    
    a = 10;
    b = 20;
    resultado = a + b;
    
    return resultado;
}"""

print("=" * 60)
print("TEST: Compilación desde GUI")
print("=" * 60)

compiler = Compiler()
assembler = Assembler()

print("\nCódigo de entrada:")
print(code)

# Test heurística de detección
high_level_keywords = ['int ', 'return ', 'if ', 'while ', 'for ', '{', '}', '(', ')']
txt_lower = code.lower()
matches = sum(1 for kw in high_level_keywords if kw in txt_lower)
is_high_level = matches >= 3

print(f"\nDetección: {matches} keywords encontrados")
print(f"Es código de alto nivel: {is_high_level}")

if is_high_level:
    print("\n" + "=" * 60)
    print("COMPILANDO...")
    print("=" * 60)
    
    try:
        result = compiler.compile(code)
        asm_code = result['asm']
        
        print("\nASM generado:")
        print(asm_code)
        
        print("\n" + "=" * 60)
        print("ENSAMBLANDO...")
        print("=" * 60)
        
        asm_result = assembler.assemble(asm_code)
        binary = asm_result['binary']
        
        print(f"\nBinario generado: {len(binary)} instrucciones")
        print(f"Todas 64 bits: {all(len(i)==64 for i in binary)}")
        print(f"\nPrimeras 3 instrucciones:")
        for i, instr in enumerate(binary[:3]):
            print(f"  {i}: {instr}")
        
        print("\n✓ COMPILACIÓN Y ENSAMBLADO EXITOSOS")
        
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
