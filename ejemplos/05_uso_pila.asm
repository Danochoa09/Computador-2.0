; Ejemplo 5: Uso de Pila
; Demuestra el uso de la pila con APILA y DESAPILA

; Inicializar valores
ICARGA R4, 10
ICARGA R5, 20
ICARGA R6, 30

; Apilar valores
APILA R4           ; Apilar 10
APILA R5           ; Apilar 20
APILA R6           ; Apilar 30

; Limpiar registros
LIMP R4
LIMP R5
LIMP R6

; Desapilar en orden inverso
DESAPILA R6        ; R6 = 30
DESAPILA R5        ; R5 = 20
DESAPILA R4        ; R4 = 10

; Sumar todos
SUMA R7, R4, R5    ; R7 = 10 + 20
SUMA R7, R7, R6    ; R7 = 30 + 30 = 60

; Guardar resultado
GUARD 65536, R7

; Detener
PARA
