; Ejemplo 2: Suma de N números consecutivos
; Calcula la suma de los primeros N números (1+2+3+...+N)

; Inicializar variables
ICARGA R4, 10      ; N = 10 (suma de 1 a 10)
ICARGA R5, 0       ; suma = 0
ICARGA R6, 1       ; contador = 1

; Etiqueta del bucle
loop:
    ; Sumar contador a la suma
    SUMA R5, R6        ; suma = suma + contador
    
    ; Incrementar contador
    INCRE R6           ; contador++
    
    ; Comparar contador con N
    COPIA R7, R6       ; R7 = contador
    COMP R7, R4        ; R7 - N
    
    ; Si contador <= N, continuar bucle
    SINEG loop         ; Si contador < N, saltar a loop
    SICERO loop        ; Si contador == N, saltar a loop

; Guardar resultado en memoria
GUARD 65536, R5    ; Guardar suma en DATA

; Detener
PARA
