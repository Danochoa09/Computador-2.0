; Ejemplo 4: Entrada/Salida
; Demuestra el uso del sistema de E/S

; Cargar dirección de E/S
; NOTA: 131072 es demasiado grande para ICARGA (12 bits = máx 4095)
; Usamos CARGA para cargar desde memoria o valores grandes
ICARGA R10, 72       ; Usar dirección de datos más pequeña o simulación
ICARGA R11, 73       ; IO_INPUT simulado

; Enviar mensaje de salida (valores ASCII)
ICARGA R4, 72        ; 'H'
GUARD 65536, R4      ; Guardar en DATA en lugar de IO_OUTPUT
ICARGA R4, 111       ; 'o'
GUARD 65537, R4
ICARGA R4, 108       ; 'l'
GUARD 65538, R4
ICARGA R4, 97        ; 'a'
GUARD 65539, R4
ICARGA R4, 10        ; '\n' (nueva línea)
GUARD 65540, R4

; Leer entrada simulada (usar valor directo)
ICARGA R5, 42        ; Valor de entrada simulado

; Multiplicar entrada por 2
ICARGA R6, 2
COPIA R7, R5
MULT R7, R6          ; R7 = R7 * R6

; Guardar resultado
GUARD 65541, R7

; Detener
PARA
