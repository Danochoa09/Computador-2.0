# Ejemplos de Programas para Computador 2.0

Este directorio contiene programas de ejemplo en lenguaje ensamblador para el Computador 2.0.

## Lista de Ejemplos

### 01_suma_simple.asm
Programa básico que suma dos números y guarda el resultado en memoria.
- **Conceptos**: Carga inmediata, operaciones aritméticas, almacenamiento

### 02_suma_consecutivos.asm
Calcula la suma de los primeros N números consecutivos (1+2+3+...+N).
- **Conceptos**: Bucles, comparaciones, saltos condicionales
- **Resultado esperado**: Para N=10, suma = 55

### 03_factorial.asm
Calcula el factorial de un número (N!).
- **Conceptos**: Bucles, multiplicación, comparaciones
- **Resultado esperado**: Para N=5, factorial = 120

### 04_entrada_salida.asm
Demuestra el uso del sistema de Entrada/Salida.
- **Conceptos**: E/S, lectura/escritura en direcciones especiales
- **Interacción**: Muestra "Hola" y lee un valor del usuario

### 05_uso_pila.asm
Demuestra el uso de la pila con operaciones APILA y DESAPILA.
- **Conceptos**: Pila, APILA, DESAPILA, manejo de Stack Pointer

## Cómo usar los ejemplos

1. **Abrir el emulador**: Ejecutar `python main.py` o `python src/views/interfaz.py`

2. **Cargar un ejemplo**: 
   - Menú → Archivo → Abrir Código ASM
   - Seleccionar uno de los archivos .asm

3. **Ensamblar**: 
   - Clic en botón "Ensamblar"
   - El código binario aparecerá en el editor

4. **Cargar a VM**: 
   - Clic en "Cargar a VM"
   - El programa se carga en la memoria

5. **Ejecutar**:
   - "Ejecutar" para correr todo el programa
   - "Paso" para ejecutar instrucción por instrucción

6. **Ver resultados**:
   - Panel de Registros: ver valores de registros
   - Panel de Memoria: ver contenido de memoria
   - Terminal E/S: ver salida de E/S

## Estructura de un programa

```asm
; Comentarios empiezan con punto y coma

; Cargar valores
ICARGA R4, 10      ; Cargar inmediato en R4

; Operaciones
SUMA R5, R4, R4    ; R5 = R4 + R4

; Almacenar
GUARD 65536, R5    ; Guardar R5 en dirección 65536

; Detener
PARA               ; Finalizar programa
```

## Registros Especiales

- **R0 (PC)**: Program Counter
- **R1 (SP)**: Stack Pointer
- **R2 (FP)**: Frame Pointer
- **R3 (ESTADO)**: Registro de estado/flags
- **R4-R30**: Registros de propósito general
- **R31**: Registro de retorno de funciones

## Regiones de Memoria

- **0x00000 - 0x0FFFF** (0-65535): STACK (Pila)
- **0x10000 - 0x1FFFF** (65536-131071): DATA (Datos)
- **0x20000 - 0x2FFFF** (131072-196607): I/O (Entrada/Salida)
- **0x30000 - 0xFFFFF** (196608-1048575): CODE (Código)

## Direcciones de E/S

- **131072** (0x20000): Salida (OUTPUT)
- **131073** (0x20001): Entrada (INPUT)
- **131074** (0x20002): Estado (STATUS)
