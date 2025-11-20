#!/usr/bin/env python
"""Test ASM tokens display"""

from src.models.Preprocessor import Preprocessor

asm_code = """; Código generado por Compiler

; Función: main
main:
; Declaración: int a
ICARGA R4, 0
; Declaración: int b
ICARGA R5, 0
; Declaración: int resultado
ICARGA R6, 0
ICARGA R7, 10
COPIA R4, R7
ICARGA R8, 20
COPIA R5, R8
SUMA R4, R5
COPIA R6, R4
COPIA R4, R6
VUELVE

PARA
"""

print("=" * 60)
print("TEST: Tokens de ASM (Preprocessor)")
print("=" * 60)

prep = Preprocessor()

try:
    result = prep.preprocess(asm_code)
    
    labels = result.get('labels', {})
    symbols = result.get('symbols', {})
    
    print(f"\nETIQUETAS encontradas: {len(labels)}")
    for name, addr in labels.items():
        print(f"  {name}: 0x{addr:X}")
    
    print(f"\nSÍMBOLOS encontrados: {len(symbols)}")
    for name, info in symbols.items():
        tipo = info.get('type', 'unknown')
        valor = info.get('address', info.get('value', '-'))
        print(f"  {name} ({tipo}): {valor}")
    
    print("\n✓ PREPROCESSOR FUNCIONA CORRECTAMENTE")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
