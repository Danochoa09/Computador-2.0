#!/usr/bin/env python
"""Test script to verify both examples work correctly"""

from src.models.VirtualMachine import VirtualMachine
from src.models.Assembler import Assembler
from src.models.Compiler import Compiler

def test_suma_simple():
    """Test 01_suma_simple.asm"""
    print("=" * 60)
    print("TEST: 01_suma_simple.asm")
    print("=" * 60)
    
    vm = VirtualMachine()
    assembler = Assembler()
    
    with open('ejemplos/01_suma_simple.asm', 'r', encoding='utf-8') as f:
        code = f.read()
    
    print("Assembling...")
    result = assembler.assemble(code)
    print(f"Generated {len(result['binary'])} instructions")
    print(f"All 64 bits: {all(len(i)==64 for i in result['binary'])}")
    
    print("\nLoading into VM...")
    vm.load_program(result['binary'], set_pc=True)
    
    print(f"Initial state: R4={vm.cpu.registers[4]}, R5={vm.cpu.registers[5]}, R6={vm.cpu.registers[6]}")
    
    print("\nExecuting...")
    vm.run(max_steps=20)
    
    print(f"\nFinal state:")
    print(f"  R4 = {vm.cpu.registers[4]} (should be 10)")
    print(f"  R5 = {vm.cpu.registers[5]} (should be 20)")
    print(f"  R6 = {vm.cpu.registers[6]} (should be 30)")
    print(f"  Memory[65536] = {vm.memory.read(65536)} (should be 30)")
    print(f"  Halted: {vm.cpu.halted}")
    
    success = (vm.cpu.registers[4] == 10 and 
               vm.cpu.registers[5] == 20 and 
               vm.cpu.registers[6] == 30 and
               vm.memory.read(65536) == 30)
    
    print(f"\n{'✓ PASSED' if success else '✗ FAILED'}")
    return success

def test_alto_nivel_suma():
    """Test 06_alto_nivel_suma.txt"""
    print("\n" + "=" * 60)
    print("TEST: 06_alto_nivel_suma.txt")
    print("=" * 60)
    
    vm = VirtualMachine()
    compiler = Compiler()
    assembler = Assembler()
    
    with open('ejemplos/06_alto_nivel_suma.txt', 'r', encoding='utf-8') as f:
        code = f.read()
    
    print("Compiling...")
    compile_result = compiler.compile(code)
    print("Generated ASM:")
    print(compile_result['asm'])
    
    print("\nAssembling...")
    asm_result = assembler.assemble(compile_result['asm'])
    print(f"Generated {len(asm_result['binary'])} instructions")
    print(f"All 64 bits: {all(len(i)==64 for i in asm_result['binary'])}")
    
    print("\nLoading into VM...")
    vm.load_program(asm_result['binary'], set_pc=True)
    
    print(f"Initial state: R4={vm.cpu.registers[4]}, R5={vm.cpu.registers[5]}, R6={vm.cpu.registers[6]}")
    
    print("\nExecuting...")
    vm.run(max_steps=30)
    
    print(f"\nFinal state:")
    print(f"  R4 = {vm.cpu.registers[4]} (should be 30 - resultado)")
    print(f"  R5 = {vm.cpu.registers[5]} (should be 20 - b)")
    print(f"  R6 = {vm.cpu.registers[6]} (should be 30 - resultado)")
    print(f"  Halted: {vm.cpu.halted}")
    
    # El resultado debería estar en R4 (convención de retorno) y R6 (variable resultado)
    success = (vm.cpu.registers[6] == 30)
    
    print(f"\n{'✓ PASSED' if success else '✗ FAILED'}")
    return success

if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# TESTING COMPUTADOR 2.0 EXAMPLES")
    print("#" * 60 + "\n")
    
    test1 = test_suma_simple()
    test2 = test_alto_nivel_suma()
    
    print("\n" + "#" * 60)
    print("# SUMMARY")
    print("#" * 60)
    print(f"01_suma_simple.asm:     {'✓ PASSED' if test1 else '✗ FAILED'}")
    print(f"06_alto_nivel_suma.txt: {'✓ PASSED' if test2 else '✗ FAILED'}")
    print(f"\nOverall: {'✓ ALL TESTS PASSED' if test1 and test2 else '✗ SOME TESTS FAILED'}")
