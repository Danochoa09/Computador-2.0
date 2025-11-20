; Ejemplo 1: Suma Simple
; Este programa suma dos números y guarda el resultado

; Cargar valores inmediatos
ICARGA R4, 10      ; R4 = 10
ICARGA R5, 20      ; R5 = 20

; Sumar (formato R usa 2 operandos: Rd = Rd + Rs)
COPIA R6, R4       ; R6 = R4 (10)
SUMA R6, R5        ; R6 = R6 + R5 = 30

; Guardar resultado en memoria (dirección de datos)
GUARD 65536, R6    ; Guardar en primera posición de DATA

; Detener
PARA
