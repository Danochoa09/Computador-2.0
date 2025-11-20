; Ejemplo 3: Factorial de un número
; Calcula el factorial de N (N!)

; Cargar N
ICARGA R4, 5       ; N = 5 (calcular 5!)
ICARGA R5, 1       ; resultado = 1
ICARGA R6, 1       ; contador = 1

; Bucle principal
bucle:
    ; Comparar contador con N
    COPIA R7, R6       ; R7 = contador
    COMP R7, R4        ; R7 - N
    
    ; Si contador > N, terminar
    SIPOS fin          ; Si contador > N, ir a fin
    
    ; Multiplicar resultado por contador
    MULT R5, R6        ; resultado = resultado * contador
    
    ; Incrementar contador
    INCRE R6           ; contador++
    
    ; Repetir bucle
    SALTA bucle

fin:
    ; Guardar resultado en memoria
    GUARD 65536, R5    ; Guardar factorial en DATA
    
    ; Detener
    PARA
