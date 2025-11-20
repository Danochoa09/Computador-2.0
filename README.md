# Computador 2.0 - Emulador

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

Emulador completo de arquitectura de computador de 64 bits con 32 registros, memoria segmentada, compilador de alto nivel y soporte para entrada/salida.

## 🚀 Características

- **CPU de 64 bits** con 32 registros de propósito general
- **Memoria segmentada** de 1MB:
  - Pila (Stack): 0-65535
  - Datos (Data): 65536-131071
  - E/S (I/O): 131072-196607
  - Código (Code): 196608-1048575
- **ISA completo** con 6 formatos de instrucción (C, RR, R, J, I, II)
- **Pipeline de compilación completo**:
  - **Preprocesador**: manejo de labels, símbolos, directivas
  - **Compilador de alto nivel**: código tipo C/Pascal → ASM
  - **Analizador léxico y sintáctico**: tokenización y parsing
  - **Ensamblador**: convierte ASM a código relocalizable
  - **Enlazador-cargador**: carga módulos en memoria
- **Ventana de Compilación** con 3 paneles:
  - Código de Alto Nivel
  - Código Assembler (intermedio)
  - Código Relocalizable (binario)
- **Sistema de E/S** con callbacks
- **Interfaz gráfica** completa con Tkinter
- **Ejecución paso a paso** y continua
- **Visualización en tiempo real** de registros, memoria y banderas

## 📋 Requisitos

- Python 3.8 o superior
- Tkinter (incluido con Python estándar)

## 🔧 Instalación

```bash
# Clonar el repositorio
cd "Computador 2.0"

# Instalar dependencias (si las hay)
pip install -r requirements.txt
```

## 🎮 Uso

### Ejecutar el emulador

```bash
python main.py
```

O directamente:

```bash
python src/views/interfaz.py
```

## 🔄 Flujo de Compilación

El emulador sigue el flujo clásico de compilación:

```
Código Alto Nivel
    ↓
[Preprocesador] → Labels, símbolos, directivas
    ↓
[Análisis Léxico] → Tokens
    ↓
[Análisis Sintáctico] → AST
    ↓
[Compilador] → Código ASM intermedio
    ↓
[Ensamblador] → Código relocalizable (binario)
    ↓
[Enlazador-Cargador] → Memoria de la VM
    ↓
[Ejecución]
```

### Ventana de Compilación

La **Ventana de Compilación** permite ver cada etapa:

1. **Panel Izquierdo (Alto Nivel)**:
   - Escribir o cargar código de alto nivel
   - Botón "Compilar": genera código ASM
   - Botón "Tokens": muestra análisis léxico

2. **Panel Central (Assembler)**:
   - Código ASM generado por el compilador
   - Editable manualmente
   - Botón "Ensamblar": genera código binario
   - Botón "Tokens": muestra tabla de símbolos

3. **Panel Derecho (Relocalizable)**:
   - Código binario (máquina)
   - Campo "Dirección carga": especificar dónde cargar
   - Botón "Enlazar Cargar": carga en la VM
   - Botón "Guardar BIN": guardar archivo binario

### Usar desde código Python

```python
from src.models.VirtualMachine import VirtualMachine
from src.models.Assembler import Assembler

# Crear instancias
vm = VirtualMachine()
asm = Assembler()

# Ensamblar código
codigo_asm = """
ICARGA R4, 10
ICARGA R5, 20
SUMA R6, R4, R5
GUARD 65536, R6
PARA
"""

resultado = asm.assemble(codigo_asm)
binario = resultado['binary']

# Cargar y ejecutar
vm.load_program(binario)
vm.run()

# Ver estado
vm.print_state()
```

## 📁 Estructura del Proyecto

```
Computador 2.0/
├── src/
│   ├── models/
│   │   ├── CPU.py              # Unidad Central de Proceso
│   │   ├── Memory.py           # Gestión de memoria
│   │   ├── VirtualMachine.py   # Máquina virtual
│   │   ├── Assembler.py        # Ensamblador
│   │   └── LinkerLoader.py     # Enlazador-cargador
│   ├── views/
│   │   └── interfaz.py         # Interfaz gráfica
│   └── utils/
│       └── (utilidades futuras)
├── ejemplos/
│   ├── 01_suma_simple.asm
│   ├── 02_suma_consecutivos.asm
│   ├── 03_factorial.asm
│   ├── 04_entrada_salida.asm
│   ├── 05_uso_pila.asm
│   └── README.md
├── ISA.json                    # Definición del ISA
├── opcodes.json                # Códigos de operación
├── main.py                     # Archivo principal
├── requirements.txt
└── README.md
```

## 📖 Arquitectura

### Registros

- **R0 (PC)**: Program Counter
- **R1 (SP)**: Stack Pointer
- **R2 (FP)**: Frame Pointer
- **R3 (ESTADO)**: Registro de estado con flags
- **R4-R30**: Registros de propósito general
- **R31**: Registro de retorno

### Banderas (Flags)

- **Zero (Z)**: Resultado es cero
- **Positive (P)**: Resultado es positivo
- **Negative (N)**: Resultado es negativo
- **Overflow (O)**: Desbordamiento aritmético

### Formatos de Instrucción

1. **Formato C (64 bits)**: Sin operandos - `PROCRASTINA`, `VUELVE`, `PARA`
2. **Formato RR (59 bits)**: Un registro - `NOT`, `INCRE`, `APILA`, `DESAPILA`
3. **Formato R (54 bits)**: Tres registros - `SUMA`, `RESTA`, `MULT`, `DIVI`
4. **Formato J (40 bits)**: Saltos - `SALTA`, `LLAMA`, `SICERO`, `SINCERO`
5. **Formato I (35 bits)**: Registro + inmediato largo - `CARGA`, `GUARD`
6. **Formato II (27 bits)**: Registro + inmediato corto - `ICARGA`, `ISUMA`

### Instrucciones Disponibles

**Aritméticas**: SUMA, RESTA, MULT, DIVI, ISUMA, IRESTA, IMULT, IDIVI

**Lógicas**: AND, OR, XOR, NOT, IAND, IOR, IXOR

**Transferencia**: CARGA, GUARD, COPIA, ICARGA, CARGAIND, GUARDIND

**Control de flujo**: SALTA, LLAMA, VUELVE, SICERO, SINCERO, SIPOS, SINEG, SIMAYOR, SIMENOR, SIOVERFL, SIREGCERO, SIREGNCERO

**Pila**: APILA, DESAPILA

**Especiales**: PROCRASTINA (NOP), PARA (HALT), LIMP, INCRE, DECRE, COMP, ICOMP, INTERRUP

## 🔍 Ejemplos

Ver la carpeta [`ejemplos/`](ejemplos/) para programas de ejemplo comentados.

### Ejemplo simple: Suma

```asm
; Suma dos números
ICARGA R4, 10      ; R4 = 10
ICARGA R5, 20      ; R5 = 20
SUMA R6, R4, R5    ; R6 = R4 + R5
GUARD 65536, R6    ; Guardar en memoria
PARA               ; Detener
```

## 🧪 Testing

Para probar el emulador:

1. Abrir la interfaz gráfica
2. Cargar un ejemplo desde `ejemplos/`
3. Hacer clic en "Ensamblar"
4. Hacer clic en "Cargar a VM"
5. Ejecutar con "▶ Ejecutar" o "⏯ Paso"

## 📝 Formato de Código Ensamblador

- Comentarios con `;` o `//`
- Etiquetas terminan en `:`
- Instrucciones en mayúsculas o minúsculas
- Operandos separados por comas
- Números: decimal, hexadecimal (0x), binario (0b)

```asm
inicio:              ; Etiqueta
    ICARGA R4, 0x10  ; Hexadecimal
    ISUMA R4, 5      ; Decimal
    SALTA inicio     ; Referencia a etiqueta
```

## 🛠️ Desarrollo

### Agregar nuevas instrucciones

1. Editar `ISA.json` con el nuevo mnemónico
2. Editar `opcodes.json` con el código binario
3. Implementar en `CPU.py` el método de ejecución
4. Actualizar `Assembler.py` si es necesario

### Extender funcionalidad

- **CPU.py**: Lógica de ejecución de instrucciones
- **Memory.py**: Gestión de memoria y callbacks de E/S
- **VirtualMachine.py**: Integración y control de ejecución
- **Assembler.py**: Conversión ASM ↔ Binario
- **LinkerLoader.py**: Enlazado de módulos

## 📄 Licencia

Este proyecto fue desarrollado para propósitos educativos.

## 👥 Contribuciones

Desarrollado para el curso de Lenguajes de Programación - Universidad Nacional de Colombia

## 📧 Contacto

Para dudas o sugerencias sobre el emulador, consultar la documentación en el PDF adjunto.

---

**Computador 2.0** - Emulador educativo de arquitectura de computador 🖥️
