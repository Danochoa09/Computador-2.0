"""
Módulo Parser (Analizador Sintáctico) para Computador 2.0
Analiza sintácticamente los tokens y genera un AST (Árbol de Sintaxis Abstracta)
"""

from .Lexer import TokenType, Token


class ASTNode:
    """Nodo del árbol de sintaxis abstracta."""
    def __init__(self, node_type, **kwargs):
        self.type = node_type
        self.attributes = kwargs
    
    def __repr__(self):
        attrs = ', '.join(f"{k}={v}" for k, v in self.attributes.items())
        return f"ASTNode({self.type}, {attrs})"


class Parser:
    """Analizador sintáctico."""
    
    def __init__(self, tokens):
        """
        Inicializa el parser.
        
        Args:
            tokens (list): Lista de tokens del lexer
        """
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0] if tokens else None
    
    def parse(self):
        """
        Parsea el programa completo.
        
        Returns:
            ASTNode: Nodo raíz del AST (programa)
        """
        statements = []
        
        while not self._check(TokenType.EOF):
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        
        return ASTNode('program', statements=statements)
    
    def _advance(self):
        """Avanza al siguiente token."""
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
            self.current_token = self.tokens[self.pos]
    
    def _check(self, token_type):
        """Verifica si el token actual es del tipo dado."""
        return self.current_token and self.current_token.type == token_type
    
    def _match(self, *token_types):
        """Verifica y consume un token si coincide con alguno de los tipos."""
        for token_type in token_types:
            if self._check(token_type):
                token = self.current_token
                self._advance()
                return token
        return None
    
    def _expect(self, token_type, message="Token inesperado"):
        """Espera un token específico o lanza error."""
        if not self._check(token_type):
            raise SyntaxError(f"{message}. Esperado {token_type.name}, obtenido {self.current_token.type.name} en línea {self.current_token.line}")
        token = self.current_token
        self._advance()
        return token
    
    def _parse_statement(self):
        """Parsea una declaración."""
        # Declaración de variable o función
        if self._check(TokenType.INT):
            # Guardar posición para mirar adelante
            saved_pos = self.pos
            self._advance()  # Consumir 'int'
            
            if self._check(TokenType.IDENTIFIER):
                name_token = self.current_token
                self._advance()  # Consumir identificador
                
                # Si el siguiente es '(', es una función
                if self._check(TokenType.LPAREN):
                    # Restaurar posición y parsear como función
                    self.pos = saved_pos
                    self.current_token = self.tokens[self.pos]
                    return self._parse_function_declaration()
                else:
                    # Es una declaración de variable, restaurar y parsear
                    self.pos = saved_pos
                    self.current_token = self.tokens[self.pos]
                    return self._parse_var_declaration()
            else:
                # Restaurar y parsear como variable
                self.pos = saved_pos
                self.current_token = self.tokens[self.pos]
                return self._parse_var_declaration()
        
        # If statement
        elif self._check(TokenType.IF):
            return self._parse_if_statement()
        
        # While loop
        elif self._check(TokenType.WHILE):
            return self._parse_while_statement()
        
        # For loop
        elif self._check(TokenType.FOR):
            return self._parse_for_statement()
        
        # Return statement
        elif self._check(TokenType.RETURN):
            return self._parse_return_statement()
        
        # Bloque
        elif self._check(TokenType.LBRACE):
            return self._parse_block()
        
        # Expression statement (asignación, llamada a función)
        else:
            return self._parse_expression_statement()
    
    def _parse_function_declaration(self):
        """Parsea una declaración de función: int main() { ... }"""
        self._advance()  # Consumir 'int'
        
        name = self._expect(TokenType.IDENTIFIER, "Esperado nombre de función")
        
        self._expect(TokenType.LPAREN, "Esperado '(' después de nombre de función")
        # Por ahora no parseamos parámetros
        self._expect(TokenType.RPAREN, "Esperado ')' después de parámetros")
        
        body = self._parse_block()
        
        return ASTNode('function_declaration', name=name.value, body=body)
    
    def _parse_var_declaration(self):
        """Parsea una declaración de variable: int x = 5;"""
        self._advance()  # Consumir 'int'
        
        name = self._expect(TokenType.IDENTIFIER, "Esperado nombre de variable")
        
        value = None
        if self._match(TokenType.ASSIGN):
            value = self._parse_expression()
        
        self._expect(TokenType.SEMICOLON, "Esperado ';' después de declaración")
        
        return ASTNode('var_declaration', name=name.value, value=value)
    
    def _parse_if_statement(self):
        """Parsea un if statement."""
        self._advance()  # Consumir 'if'
        
        self._expect(TokenType.LPAREN, "Esperado '(' después de 'if'")
        condition = self._parse_expression()
        self._expect(TokenType.RPAREN, "Esperado ')' después de condición")
        
        then_branch = self._parse_statement()
        
        else_branch = None
        if self._match(TokenType.ELSE):
            else_branch = self._parse_statement()
        
        return ASTNode('if_statement', condition=condition, then_branch=then_branch, else_branch=else_branch)
    
    def _parse_while_statement(self):
        """Parsea un while loop."""
        self._advance()  # Consumir 'while'
        
        self._expect(TokenType.LPAREN, "Esperado '(' después de 'while'")
        condition = self._parse_expression()
        self._expect(TokenType.RPAREN, "Esperado ')' después de condición")
        
        body = self._parse_statement()
        
        return ASTNode('while_statement', condition=condition, body=body)
    
    def _parse_for_statement(self):
        """Parsea un for loop: for(init; cond; update) body"""
        self._advance()  # Consumir 'for'
        
        self._expect(TokenType.LPAREN, "Esperado '(' después de 'for'")
        
        # Inicialización
        init = None
        if not self._check(TokenType.SEMICOLON):
            init = self._parse_expression()
        self._expect(TokenType.SEMICOLON)
        
        # Condición
        condition = None
        if not self._check(TokenType.SEMICOLON):
            condition = self._parse_expression()
        self._expect(TokenType.SEMICOLON)
        
        # Actualización
        update = None
        if not self._check(TokenType.RPAREN):
            update = self._parse_expression()
        self._expect(TokenType.RPAREN)
        
        body = self._parse_statement()
        
        return ASTNode('for_statement', init=init, condition=condition, update=update, body=body)
    
    def _parse_return_statement(self):
        """Parsea un return statement."""
        self._advance()  # Consumir 'return'
        
        value = None
        if not self._check(TokenType.SEMICOLON):
            value = self._parse_expression()
        
        self._expect(TokenType.SEMICOLON)
        
        return ASTNode('return_statement', value=value)
    
    def _parse_block(self):
        """Parsea un bloque: { statements }"""
        self._expect(TokenType.LBRACE)
        
        statements = []
        while not self._check(TokenType.RBRACE) and not self._check(TokenType.EOF):
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
        
        self._expect(TokenType.RBRACE)
        
        return ASTNode('block', statements=statements)
    
    def _parse_expression_statement(self):
        """Parsea una expresión como statement."""
        expr = self._parse_expression()
        self._expect(TokenType.SEMICOLON)
        return ASTNode('expression_statement', expression=expr)
    
    def _parse_expression(self):
        """Parsea una expresión (asignación o lógica)."""
        return self._parse_assignment()
    
    def _parse_assignment(self):
        """Parsea una asignación: x = expr"""
        expr = self._parse_or()
        
        if self._match(TokenType.ASSIGN):
            value = self._parse_assignment()
            return ASTNode('assignment', target=expr, value=value)
        
        return expr
    
    def _parse_or(self):
        """Parsea OR lógico."""
        expr = self._parse_and()
        
        while self._match(TokenType.OR):
            op = 'or'
            right = self._parse_and()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_and(self):
        """Parsea AND lógico."""
        expr = self._parse_equality()
        
        while self._match(TokenType.AND):
            op = 'and'
            right = self._parse_equality()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_equality(self):
        """Parsea comparaciones de igualdad."""
        expr = self._parse_comparison()
        
        while True:
            if self._match(TokenType.EQUAL):
                op = '=='
            elif self._match(TokenType.NOT_EQUAL):
                op = '!='
            else:
                break
            
            right = self._parse_comparison()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_comparison(self):
        """Parsea comparaciones relacionales."""
        expr = self._parse_addition()
        
        while True:
            if self._match(TokenType.LESS_THAN):
                op = '<'
            elif self._match(TokenType.GREATER_THAN):
                op = '>'
            elif self._match(TokenType.LESS_EQUAL):
                op = '<='
            elif self._match(TokenType.GREATER_EQUAL):
                op = '>='
            else:
                break
            
            right = self._parse_addition()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_addition(self):
        """Parsea suma y resta."""
        expr = self._parse_multiplication()
        
        while True:
            if self._match(TokenType.PLUS):
                op = '+'
            elif self._match(TokenType.MINUS):
                op = '-'
            else:
                break
            
            right = self._parse_multiplication()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_multiplication(self):
        """Parsea multiplicación, división y módulo."""
        expr = self._parse_unary()
        
        while True:
            if self._match(TokenType.MULTIPLY):
                op = '*'
            elif self._match(TokenType.DIVIDE):
                op = '/'
            elif self._match(TokenType.MODULO):
                op = '%'
            else:
                break
            
            right = self._parse_unary()
            expr = ASTNode('binary_op', left=expr, op=op, right=right)
        
        return expr
    
    def _parse_unary(self):
        """Parsea operadores unarios."""
        if self._match(TokenType.NOT, TokenType.MINUS):
            op = '-' if self.tokens[self.pos - 1].type == TokenType.MINUS else 'not'
            expr = self._parse_unary()
            return ASTNode('unary_op', op=op, operand=expr)
        
        return self._parse_primary()
    
    def _parse_primary(self):
        """Parsea expresiones primarias."""
        # Número
        if self._match(TokenType.NUMBER):
            return ASTNode('literal', value=self.tokens[self.pos - 1].value)
        
        # Identificador
        if self._match(TokenType.IDENTIFIER):
            name = self.tokens[self.pos - 1].value
            
            # Llamada a función
            if self._match(TokenType.LPAREN):
                args = []
                if not self._check(TokenType.RPAREN):
                    args.append(self._parse_expression())
                    while self._match(TokenType.COMMA):
                        args.append(self._parse_expression())
                self._expect(TokenType.RPAREN)
                return ASTNode('function_call', name=name, args=args)
            
            # Variable
            return ASTNode('variable', name=name)
        
        # Expresión parentizada
        if self._match(TokenType.LPAREN):
            expr = self._parse_expression()
            self._expect(TokenType.RPAREN)
            return expr
        
        raise SyntaxError(f"Expresión inesperada en línea {self.current_token.line}")
