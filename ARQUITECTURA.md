# Arquitectura del Compilador - Computador 2.0

## Estructura de Módulos

```
src/
├── models/                    # Componentes del compilador y VM
│   ├── Preprocessor.py       # Preprocesador (labels, símbolos, directivas)
│   ├── Lexer.py              # Analizador léxico (tokenización)
│   ├── Parser.py             # Analizador sintáctico (AST)
│   ├── Compiler.py           # Compilador (alto nivel → ASM)
│   ├── Assembler.py          # Ensamblador (ASM → binario)
│   ├── LinkerLoader.py       # Enlazador-cargador (relocalización)
│   ├── CPU.py                # Procesador (decode/execute)
│   ├── Memory.py             # Memoria segmentada
│   └── VirtualMachine.py     # Máquina virtual
└── views/                     # Interfaces gráficas
    ├── interfaz.py           # Interfaz principal del emulador
    └── ventana_compilacion.py # Ventana de 3 paneles
```

## Flujo de Compilación Completo

### 1. Preprocesador (Preprocessor)
**Entrada**: Código ASM con directivas  
**Salida**: Código limpio + tabla de símbolos

**Funciones**:
- Elimina comentarios (`;`, `//`)
- Identifica etiquetas (`:`)
- Procesa directivas:
  - `.DATA nombre valor` → datos en memoria
  - `.EQU nombre valor` → constantes
  - `.EXTERN nombre` → símbolos externos
  - `.GLOBAL nombre` → símbolos exportados
- Construye tabla de símbolos con direcciones
- Genera información de relocalización

**Ejemplo**:
```asm
; Entrada
inicio:
    MOVI R4, 10    ; Cargar valor
    .DATA valor 100
```
```python
# Salida
{
    'lines': ['MOVI R4, 10'],
    'labels': {'inicio': 196608},
    'symbols': {
        'inicio': {'address': 196608, 'type': 'label'},
        'valor': {'address': 196609, 'value': 100, 'type': 'data'}
    }
}
```

### 2. Analizador Léxico (Lexer)
**Entrada**: Código de alto nivel (C-like)  
**Salida**: Stream de tokens

**Tokens reconocidos**:
- Palabras clave: `int`, `if`, `else`, `while`, `for`, `return`
- Identificadores: nombres de variables
- Literales: números, strings
- Operadores: `+`, `-`, `*`, `/`, `=`, `==`, `!=`, `<`, `>`, etc.
- Delimitadores: `(`, `)`, `{`, `}`, `;`, `,`

**Ejemplo**:
```c
// Entrada
int x;
x = 10 + 5;
```
```
// Salida
INT        int        (L1:C1)
IDENTIFIER x          (L1:C5)
SEMICOLON  ;          (L1:C6)
IDENTIFIER x          (L2:C1)
ASSIGN     =          (L2:C3)
NUMBER     10         (L2:C5)
PLUS       +          (L2:C8)
NUMBER     5          (L2:C10)
SEMICOLON  ;          (L2:C11)
```

### 3. Analizador Sintáctico (Parser)
**Entrada**: Stream de tokens  
**Salida**: AST (Árbol de Sintaxis Abstracta)

**Gramática soportada**:
```
programa ::= statement*
statement ::= var_declaration | if_statement | while_statement | 
              for_statement | return_statement | expression_statement | block
var_declaration ::= 'int' IDENTIFIER ('=' expression)? ';'
if_statement ::= 'if' '(' expression ')' statement ('else' statement)?
while_statement ::= 'while' '(' expression ')' statement
for_statement ::= 'for' '(' expression? ';' expression? ';' expression? ')' statement
expression ::= assignment | or_expression
assignment ::= IDENTIFIER '=' expression
```

**Ejemplo AST**:
```python
ASTNode('program', statements=[
    ASTNode('var_declaration', name='x', value=None),
    ASTNode('expression_statement', 
        expression=ASTNode('assignment',
            target=ASTNode('variable', name='x'),
            value=ASTNode('binary_op',
                left=ASTNode('literal', value=10),
                op='+',
                right=ASTNode('literal', value=5)
            )
        )
    )
])
```

### 4. Compilador (Compiler)
**Entrada**: AST  
**Salida**: Código ensamblador

**Estrategia**:
- Asigna registros (R4+ para temporales/variables)
- Genera etiquetas únicas para saltos
- Traduce operaciones a instrucciones del ISA

**Ejemplo de traducción**:
```c
// Alto nivel
int suma;
suma = 10 + 20;
if (suma > 25) {
    suma = 0;
}
```
```asm
; ASM generado
; Declaración: int suma
MOVI R4, 0
; suma = 10 + 20
MOVI R5, 10
MOVI R6, 20
ADD R4, R5, R6
; if (suma > 25)
MOVI R7, 25
CMP R4, R7
JLE endif_0
; then branch
MOVI R4, 0
endif_0:
```

### 5. Ensamblador (Assembler)
**Entrada**: Código ASM  
**Salida**: Código binario de 64 bits

**Proceso**:
1. Llama al Preprocessor
2. Segunda pasada: ensambla cada instrucción
   - Lee mnemónico del ISA
   - Codifica operandos según formato
   - Genera palabra de 64 bits

**Formatos de instrucción**:
- **Formato C (64 bits)**: solo opcode
- **Formato RR (59+5)**: opcode + rd
- **Formato R (54+5+5)**: opcode + rd + rs + rt
- **Formato J (40+24)**: opcode + dirección
- **Formato I (35+5+24)**: opcode + rd + inmediato
- **Formato II (27+5+12+20)**: opcode + rd + inmediato + padding

**Ejemplo**:
```asm
MOVI R4, 10
```
→
```
0000100000000000000000000000000001000000000000000000000000001010
│←───────── opcode ─────────→│rd │←────── inmediato ────────→│
```

### 6. Enlazador-Cargador (LinkerLoader)
**Entrada**: Módulos relocalizables  
**Salida**: Código en memoria

**Funciones**:
- Resuelve símbolos externos
- Relocaliza direcciones
- Carga en direcciones específicas
- Parchea saltos y referencias

### 7. Máquina Virtual (VirtualMachine)
**Componentes**:
- CPU: decode + execute
- Memory: segmentada (Stack/Data/I/O/Code)
- I/O: callbacks para entrada/salida

**Modos de ejecución**:
- `step()`: ejecuta 1 instrucción
- `run()`: ejecuta hasta HALT o error
- `run_async()`: ejecuta en thread separado

## Interfaz de Usuario

### Interfaz Principal (`interfaz.py`)
- **Editor de código**: carga/edita archivos
- **Botón "Compilar"**: auto-detecta tipo (binario/ASM/alto nivel) y compila
- **Botón "Ventana de Compilación"**: abre ventana de 3 paneles
- **Controles de ejecución**: paso a paso, ejecutar, detener, reiniciar
- **Vista de registros**: 32 registros en hex/dec/bin
- **Vista de memoria**: navegación por regiones
- **Terminal E/S**: entrada/salida del programa

### Ventana de Compilación (`ventana_compilacion.py`)
**Panel 1 - Alto Nivel**:
- Editor para código C-like
- Botón "Compilar": genera ASM
- Botón "Tokens": muestra análisis léxico

**Panel 2 - Assembler**:
- Muestra código ASM generado (editable)
- Botón "Ensamblar": genera binario
- Botón "Tokens": tabla de símbolos

**Panel 3 - Relocalizable**:
- Muestra código binario
- Campo "Dirección carga (hex)"
- Botón "Enlazar Cargar": carga en VM
- Botón "Guardar BIN": exportar archivo

## Ejemplos de Uso

### Ejemplo 1: Código de Alto Nivel
```c
int main() {
    int suma;
    suma = 10 + 20;
    return suma;
}
```
**Flujo**:
1. Lexer → tokens
2. Parser → AST
3. Compiler → ASM
4. Assembler → binario
5. Cargar en VM
6. Ejecutar

### Ejemplo 2: Código ASM Directo
```asm
inicio:
    MOVI R4, 10
    MOVI R5, 20
    ADD R6, R4, R5
    HALT
```
**Flujo**:
1. Preprocessor → símbolos
2. Assembler → binario
3. Cargar en VM
4. Ejecutar

### Ejemplo 3: Código Binario Directo
```
0000100000000000000000000000000001000000000000000000000000001010
0000100000000000000000000000000001010000000000000000000000010100
...
```
**Flujo**:
1. Cargar directamente en VM
2. Ejecutar

## Extensiones Futuras

1. **Optimizador**: entre AST y generación de código
2. **Análisis semántico**: tipos, alcance, etc.
3. **Generador de código intermedio**: IR entre AST y ASM
4. **Depurador**: breakpoints, watchpoints
5. **Perfilador**: conteo de instrucciones, timing
6. **Más directivas**: `.BSS`, `.TEXT`, macros
7. **Librería estándar**: funciones predefinidas
8. **Llamadas a sistema**: syscalls para I/O avanzado
