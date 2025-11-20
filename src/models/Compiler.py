"""
Módulo Compiler para Computador 2.0
Compila código de alto nivel a código ensamblador
Usa Lexer, Parser y genera código ASM intermedio
"""

from .Lexer import Lexer
from .Parser import Parser


class Compiler:
    """Compilador de alto nivel a ASM."""
    
    def __init__(self):
        """Inicializa el compilador."""
        self.lexer = Lexer()
        self.variables = {}  # nombre -> registro/dirección
        self.next_register = 4  # R4 en adelante para variables temporales
        self.label_counter = 0
        self.asm_code = []
    
    def compile(self, source_code):
        """
        Compila código de alto nivel a ensamblador.
        
        Args:
            source_code (str): Código fuente de alto nivel
            
        Returns:
            dict: {
                'asm': código ensamblador generado,
                'tokens': lista de tokens (para debugging),
                'ast': árbol sintáctico (para debugging)
            }
        """
        # Análisis léxico
        tokens = self.lexer.tokenize(source_code)
        
        # Análisis sintáctico
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Generación de código
        self.asm_code = []
        self.variables = {}
        self.next_register = 4
        self.label_counter = 0
        
        # Generar código ensamblador
        self._generate_program(ast)
        
        return {
            'asm': '\n'.join(self.asm_code),
            'tokens': tokens,
            'ast': ast
        }
    
    def get_tokens_text(self, source_code):
        """
        Retorna solo los tokens en formato texto.
        
        Args:
            source_code (str): Código fuente
            
        Returns:
            str: Tokens formateados
        """
        tokens = self.lexer.tokenize(source_code)
        return self.lexer.get_tokens_as_text()
    
    def _generate_program(self, node):
        """Genera código para el programa completo."""
        self.asm_code.append("; Código generado por Compiler")
        self.asm_code.append("")
        
        for stmt in node.attributes['statements']:
            self._generate_statement(stmt)
        
        # Terminar programa
        self.asm_code.append("")
        self.asm_code.append("PARA")
    
    def _generate_statement(self, node):
        """Genera código para una declaración."""
        if node.type == 'function_declaration':
            self._generate_function_declaration(node)
        elif node.type == 'var_declaration':
            self._generate_var_declaration(node)
        elif node.type == 'if_statement':
            self._generate_if_statement(node)
        elif node.type == 'while_statement':
            self._generate_while_statement(node)
        elif node.type == 'for_statement':
            self._generate_for_statement(node)
        elif node.type == 'return_statement':
            self._generate_return_statement(node)
        elif node.type == 'expression_statement':
            self._generate_expression(node.attributes['expression'])
        elif node.type == 'block':
            for stmt in node.attributes['statements']:
                self._generate_statement(stmt)
    
    def _generate_function_declaration(self, node):
        """Genera código para declaración de función."""
        name = node.attributes['name']
        body = node.attributes['body']
        
        self.asm_code.append(f"; Función: {name}")
        self.asm_code.append(f"{name}:")
        
        # Generar cuerpo de la función
        if body.type == 'block':
            for stmt in body.attributes['statements']:
                self._generate_statement(stmt)
        else:
            self._generate_statement(body)
    
    def _generate_var_declaration(self, node):
        """Genera código para declaración de variable."""
        name = node.attributes['name']
        value = node.attributes.get('value')
        
        # Asignar un registro para esta variable
        reg = f"R{self.next_register}"
        self.variables[name] = reg
        self.next_register += 1
        
        self.asm_code.append(f"; Declaración: int {name}")
        
        if value:
            # Evaluar valor inicial
            result_reg = self._generate_expression(value)
            if result_reg != reg:
                self.asm_code.append(f"COPIA {reg}, {result_reg}")
        else:
            # Inicializar a 0
            self.asm_code.append(f"ICARGA {reg}, 0")
    
    def _generate_if_statement(self, node):
        """Genera código para if statement."""
        condition = node.attributes['condition']
        then_branch = node.attributes['then_branch']
        else_branch = node.attributes.get('else_branch')
        
        label_else = self._new_label("else")
        label_end = self._new_label("endif")
        
        self.asm_code.append(f"; If statement")
        
        # Generar comparación y salto condicional
        # Si la condición es FALSA, saltar a else o end
        target = label_else if else_branch else label_end
        self._generate_conditional_jump(condition, target, negate=True)
        
        # Then branch
        self._generate_statement(then_branch)
        
        if else_branch:
            self.asm_code.append(f"SALTA {label_end}")
            self.asm_code.append(f"{label_else}:")
            self._generate_statement(else_branch)
        
        self.asm_code.append(f"{label_end}:")
    
    def _generate_while_statement(self, node):
        """Genera código para while loop.
        
        Usa instrucciones de salto condicional basadas en flags (SIMAYOR, SIMENOR, etc.)
        en lugar de SIREGCERO con registros booleanos.
        """
        condition = node.attributes['condition']
        body = node.attributes['body']
        
        label_start = self._new_label("while")
        label_end = self._new_label("endwhile")
        
        self.asm_code.append(f"; While loop")
        self.asm_code.append(f"{label_start}:")
        
        # Generar comparación y salto condicional
        self._generate_conditional_jump(condition, label_end, negate=True)
        
        # Cuerpo del loop
        self._generate_statement(body)
        self.asm_code.append(f"SALTA {label_start}")
        
        self.asm_code.append(f"{label_end}:")
    
    def _generate_for_statement(self, node):
        """Genera código para for loop."""
        init = node.attributes.get('init')
        condition = node.attributes.get('condition')
        update = node.attributes.get('update')
        body = node.attributes['body']
        
        label_start = self._new_label("for")
        label_end = self._new_label("endfor")
        
        self.asm_code.append(f"; For loop")
        
        # Inicialización
        if init:
            self._generate_expression(init)
        
        self.asm_code.append(f"{label_start}:")
        
        # Condición
        if condition:
            cond_reg = self._generate_expression(condition)
            self.asm_code.append(f"SIREGCERO {cond_reg}, {label_end}")
        
        # Cuerpo
        self._generate_statement(body)
        
        # Actualización
        if update:
            self._generate_expression(update)
        
        self.asm_code.append(f"SALTA {label_start}")
        self.asm_code.append(f"{label_end}:")
    
    def _generate_return_statement(self, node):
        """Genera código para return.
        
        Además de mover el valor de retorno a R4, genera una instrucción GUARD
        para almacenar el valor en memoria DATA y disparar la notificación de escritura.
        """
        value = node.attributes.get('value')
        
        if value:
            result_reg = self._generate_expression(value)
            # Mover resultado a R4 (convención de retorno)
            if result_reg != "R4":
                self.asm_code.append(f"COPIA R4, {result_reg}")
            
            # Guardar el valor de retorno en memoria DATA para que se imprima en terminal
            # Usamos una dirección fija en DATA (ej: 65536 = 0x10000 = DATA_START)
            data_addr = 65536
            self.asm_code.append(f"GUARD {data_addr}, R4")
        
        self.asm_code.append("VUELVE")
    
    def _generate_expression(self, node):
        """
        Genera código para una expresión.
        
        Returns:
            str: Registro que contiene el resultado
        """
        if node.type == 'literal':
            # Número literal
            reg = f"R{self.next_register}"
            self.next_register += 1
            value = node.attributes['value']
            self.asm_code.append(f"ICARGA {reg}, {value}")
            return reg
        
        elif node.type == 'variable':
            # Referencia a variable
            name = node.attributes['name']
            if name not in self.variables:
                raise NameError(f"Variable no definida: {name}")
            return self.variables[name]
        
        elif node.type == 'assignment':
            # Asignación
            target = node.attributes['target']
            value = node.attributes['value']
            
            if target.type != 'variable':
                raise SyntaxError("Solo se puede asignar a variables")
            
            name = target.attributes['name']
            if name not in self.variables:
                # Declaración implícita
                reg = f"R{self.next_register}"
                self.variables[name] = reg
                self.next_register += 1
            
            result_reg = self._generate_expression(value)
            target_reg = self.variables[name]
            
            if result_reg != target_reg:
                self.asm_code.append(f"COPIA {target_reg}, {result_reg}")
            
            return target_reg
        
        elif node.type == 'binary_op':
            # Operación binaria
            left = node.attributes['left']
            op = node.attributes['op']
            right = node.attributes['right']
            
            left_reg = self._generate_expression(left)
            right_reg = self._generate_expression(right)
            
            result_reg = left_reg
            
            # Mapeo de operadores a instrucciones
            op_map = {
                '+': 'SUMA',
                '-': 'RESTA',
                '*': 'MULT',
                '/': 'DIVI',
                '%': 'DIVI',  # No hay MOD en ISA, usar DIVI
                '==': 'COMP',
                '!=': 'COMP',
                '<': 'COMP',
                '>': 'COMP',
                '<=': 'COMP',
                '>=': 'COMP',
            }
            
            if op in op_map:
                instr = op_map[op]
                if op in ['+', '-', '*', '/', '%']:
                    # Formato R solo soporta 2 registros
                    # SUMA Rd, Rs: Rd = Rd + Rs
                    # Entonces primero copiamos left_reg a result_reg si es necesario
                    if left_reg != result_reg:
                        self.asm_code.append(f"COPIA {result_reg}, {left_reg}")
                    # Ahora operamos: result_reg = result_reg op right_reg
                    self.asm_code.append(f"{instr} {result_reg}, {right_reg}")
                else:
                    # Comparaciones: NO sobreescribir operandos
                    # Usar un registro temporal nuevo para el resultado
                    temp_reg = f"R{self.next_register}"
                    self.next_register += 1
                    
                    # Hacer comparación (modifica flags pero NO registros)
                    self.asm_code.append(f"COMP {left_reg}, {right_reg}")
                    
                    # Guardar resultado booleano en registro temporal
                    # La comparación establece flags, aquí simulamos resultado booleano
                    # Por simplicidad, dejamos el registro temp en 0 (false)
                    # En una implementación real, se usarían los flags
                    self.asm_code.append(f"ICARGA {temp_reg}, 0")
                    
                    result_reg = temp_reg
            
            return result_reg
        
        elif node.type == 'unary_op':
            # Operador unario
            op = node.attributes['op']
            operand = node.attributes['operand']
            
            operand_reg = self._generate_expression(operand)
            
            if op == '-':
                result_reg = f"R{self.next_register}"
                self.next_register += 1
                self.asm_code.append(f"ICARGA {result_reg}, 0")
                self.asm_code.append(f"RESTA {result_reg}, {result_reg}, {operand_reg}")
                return result_reg
            elif op == 'not':
                # TODO: implementar NOT lógico
                pass
            
            return operand_reg
        
        elif node.type == 'function_call':
            # Llamada a función (simplificada)
            name = node.attributes['name']
            args = node.attributes.get('args', [])
            
            # TODO: implementar convención de llamadas
            self.asm_code.append(f"; Llamada a {name}")
            
            result_reg = f"R{self.next_register}"
            self.next_register += 1
            return result_reg
        
        return "R4"  # Default
    
    def _new_label(self, prefix="label"):
        """Genera una nueva etiqueta única."""
        label = f"{prefix}_{self.label_counter}"
        self.label_counter += 1
        return label
    
    def _generate_conditional_jump(self, condition, target_label, negate=False):
        """Genera código para salto condicional basado en flags.
        
        Args:
            condition: Nodo de expresión de condición
            target_label: Etiqueta de destino del salto
            negate: Si True, invierte la condición (salta si es falsa en lugar de verdadera)
        """
        if condition.type != 'binary_op':
            # Condición simple (no binaria), usar SIREGCERO o SIREGNCERO
            cond_reg = self._generate_expression(condition)
            if negate:
                self.asm_code.append(f"SIREGCERO {cond_reg}, {target_label}")
            else:
                self.asm_code.append(f"SIREGNCERO {cond_reg}, {target_label}")
            return
        
        # Condición binaria (comparación)
        left = condition.attributes['left']
        op = condition.attributes['op']
        right = condition.attributes['right']
        
        left_reg = self._generate_expression(left)
        right_reg = self._generate_expression(right)
        
        # Generar COMP
        self.asm_code.append(f"COMP {left_reg}, {right_reg}")
        
        # Mapeo de operadores a instrucciones de salto
        # NOTA: El ISA no tiene instrucciones para >= o <=, necesitamos combinar
        if negate:
            # Queremos saltar cuando la condición es FALSA
            if op == '<':
                # NOT(<) es >=, necesitamos SICERO o SIPOS
                self.asm_code.append(f"SICERO {target_label}")   # Si igual, saltar
                self.asm_code.append(f"SIPOS {target_label}")    # Si mayor, saltar
            elif op == '>':
                # NOT(>) es <=, necesitamos SICERO o SIMENOR
                self.asm_code.append(f"SICERO {target_label}")
                self.asm_code.append(f"SIMENOR {target_label}")
            elif op == '<=':
                # NOT(<=) es >, necesitamos SIPOS
                self.asm_code.append(f"SIPOS {target_label}")
                # No incluir SIMAYOR porque ya SIPOS cubre >
            elif op == '>=':
                # NOT(>=) es <, necesitamos SIMENOR
                self.asm_code.append(f"SIMENOR {target_label}")
            elif op == '==':
                # NOT(==) es !=
                self.asm_code.append(f"SINCERO {target_label}")
            elif op == '!=':
                # NOT(!=) es ==
                self.asm_code.append(f"SICERO {target_label}")
            else:
                raise ValueError(f"Operador de comparación no soportado: {op}")
        else:
            # Queremos saltar cuando la condición es VERDADERA
            if op == '<':
                # < necesitamos SIMENOR
                self.asm_code.append(f"SIMENOR {target_label}")
            elif op == '>':
                # > necesitamos SIPOS
                self.asm_code.append(f"SIPOS {target_label}")
                # No incluir SIMAYOR porque ya SIPOS cubre >
            elif op == '<=':
                # <= necesitamos SICERO o SIMENOR
                self.asm_code.append(f"SICERO {target_label}")
                self.asm_code.append(f"SIMENOR {target_label}")
            elif op == '>=':
                # >= necesitamos SICERO o SIPOS
                self.asm_code.append(f"SICERO {target_label}")
                self.asm_code.append(f"SIPOS {target_label}")
            elif op == '==':
                # == necesitamos SICERO
                self.asm_code.append(f"SICERO {target_label}")
            elif op == '!=':
                # != necesitamos SINCERO
                self.asm_code.append(f"SINCERO {target_label}")
            else:
                raise ValueError(f"Operador de comparación no soportado: {op}")

