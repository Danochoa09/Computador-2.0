"""
Módulo Lexer (Analizador Léxico) para Computador 2.0
Tokeniza código de alto nivel similar a C/Pascal
"""

import re
from enum import Enum, auto


class TokenType(Enum):
    """Tipos de tokens."""
    # Palabras clave
    INT = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    RETURN = auto()
    VOID = auto()
    
    # Identificadores y literales
    IDENTIFIER = auto()
    NUMBER = auto()
    STRING = auto()
    
    # Operadores
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    ASSIGN = auto()
    
    # Operadores de comparación
    EQUAL = auto()
    NOT_EQUAL = auto()
    LESS_THAN = auto()
    GREATER_THAN = auto()
    LESS_EQUAL = auto()
    GREATER_EQUAL = auto()
    
    # Operadores lógicos
    AND = auto()
    OR = auto()
    NOT = auto()
    
    # Delimitadores
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    SEMICOLON = auto()
    COMMA = auto()
    
    # Especiales
    EOF = auto()
    NEWLINE = auto()


class Token:
    """Representa un token."""
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
    
    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:C{self.column})"


class Lexer:
    """Analizador léxico."""
    
    # Palabras clave
    KEYWORDS = {
        'int': TokenType.INT,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'while': TokenType.WHILE,
        'for': TokenType.FOR,
        'return': TokenType.RETURN,
        'void': TokenType.VOID,
        'and': TokenType.AND,
        'or': TokenType.OR,
        'not': TokenType.NOT,
    }
    
    def __init__(self):
        """Inicializa el lexer."""
        self.text = ""
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
    
    def tokenize(self, text):
        """
        Tokeniza el texto de entrada.
        
        Args:
            text (str): Código fuente
            
        Returns:
            list: Lista de tokens
        """
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        
        while self.pos < len(self.text):
            self._skip_whitespace()
            
            if self.pos >= len(self.text):
                break
            
            # Saltar comentarios
            if self._peek() == '/' and self._peek(1) == '/':
                self._skip_line_comment()
                continue
            
            if self._peek() == '/' and self._peek(1) == '*':
                self._skip_block_comment()
                continue
            
            # Números
            if self._peek().isdigit():
                self._read_number()
                continue
            
            # Identificadores y palabras clave
            if self._peek().isalpha() or self._peek() == '_':
                self._read_identifier()
                continue
            
            # Strings
            if self._peek() == '"':
                self._read_string()
                continue
            
            # Operadores de dos caracteres
            if self._match_two_char():
                continue
            
            # Operadores y delimitadores de un carácter
            if self._match_single_char():
                continue
            
            # Carácter no reconocido
            raise SyntaxError(f"Carácter inesperado '{self._peek()}' en línea {self.line}, columna {self.column}")
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
    
    def _peek(self, offset=0):
        """Mira el carácter actual sin avanzar."""
        pos = self.pos + offset
        if pos < len(self.text):
            return self.text[pos]
        return '\0'
    
    def _advance(self):
        """Avanza al siguiente carácter."""
        if self.pos < len(self.text):
            if self.text[self.pos] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1
    
    def _skip_whitespace(self):
        """Salta espacios en blanco."""
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\r\n':
            self._advance()
    
    def _skip_line_comment(self):
        """Salta comentario de línea (//)."""
        while self._peek() != '\n' and self._peek() != '\0':
            self._advance()
    
    def _skip_block_comment(self):
        """Salta comentario de bloque (/* */)."""
        self._advance()  # /
        self._advance()  # *
        
        while True:
            if self._peek() == '\0':
                raise SyntaxError("Comentario de bloque sin cerrar")
            if self._peek() == '*' and self._peek(1) == '/':
                self._advance()  # *
                self._advance()  # /
                break
            self._advance()
    
    def _read_number(self):
        """Lee un número."""
        start_col = self.column
        num_str = ""
        
        # Hexadecimal
        if self._peek() == '0' and self._peek(1) in 'xX':
            self._advance()  # 0
            self._advance()  # x
            while self._peek().isdigit() or self._peek() in 'abcdefABCDEF':
                num_str += self._peek()
                self._advance()
            value = int(num_str, 16)
        # Decimal
        else:
            while self._peek().isdigit():
                num_str += self._peek()
                self._advance()
            value = int(num_str)
        
        self.tokens.append(Token(TokenType.NUMBER, value, self.line, start_col))
    
    def _read_identifier(self):
        """Lee un identificador o palabra clave."""
        start_col = self.column
        identifier = ""
        
        while self._peek().isalnum() or self._peek() == '_':
            identifier += self._peek()
            self._advance()
        
        # Verificar si es palabra clave
        token_type = self.KEYWORDS.get(identifier, TokenType.IDENTIFIER)
        self.tokens.append(Token(token_type, identifier, self.line, start_col))
    
    def _read_string(self):
        """Lee una cadena de texto."""
        start_col = self.column
        self._advance()  # Saltar comilla inicial
        
        string_val = ""
        while self._peek() != '"' and self._peek() != '\0':
            if self._peek() == '\\':
                self._advance()
                # Secuencias de escape
                if self._peek() == 'n':
                    string_val += '\n'
                elif self._peek() == 't':
                    string_val += '\t'
                elif self._peek() == '\\':
                    string_val += '\\'
                elif self._peek() == '"':
                    string_val += '"'
                else:
                    string_val += self._peek()
                self._advance()
            else:
                string_val += self._peek()
                self._advance()
        
        if self._peek() == '\0':
            raise SyntaxError(f"String sin cerrar en línea {self.line}")
        
        self._advance()  # Saltar comilla final
        self.tokens.append(Token(TokenType.STRING, string_val, self.line, start_col))
    
    def _match_two_char(self):
        """Intenta hacer match de operadores de dos caracteres."""
        two_char = self._peek() + self._peek(1)
        start_col = self.column
        
        mapping = {
            '==': TokenType.EQUAL,
            '!=': TokenType.NOT_EQUAL,
            '<=': TokenType.LESS_EQUAL,
            '>=': TokenType.GREATER_EQUAL,
            '&&': TokenType.AND,
            '||': TokenType.OR,
        }
        
        if two_char in mapping:
            self._advance()
            self._advance()
            self.tokens.append(Token(mapping[two_char], two_char, self.line, start_col))
            return True
        
        return False
    
    def _match_single_char(self):
        """Intenta hacer match de operadores de un carácter."""
        char = self._peek()
        start_col = self.column
        
        mapping = {
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.MULTIPLY,
            '/': TokenType.DIVIDE,
            '%': TokenType.MODULO,
            '=': TokenType.ASSIGN,
            '<': TokenType.LESS_THAN,
            '>': TokenType.GREATER_THAN,
            '!': TokenType.NOT,
            '(': TokenType.LPAREN,
            ')': TokenType.RPAREN,
            '{': TokenType.LBRACE,
            '}': TokenType.RBRACE,
            '[': TokenType.LBRACKET,
            ']': TokenType.RBRACKET,
            ';': TokenType.SEMICOLON,
            ',': TokenType.COMMA,
        }
        
        if char in mapping:
            self._advance()
            self.tokens.append(Token(mapping[char], char, self.line, start_col))
            return True
        
        return False
    
    def get_tokens_as_text(self):
        """
        Retorna los tokens en formato de texto para debugging.
        
        Returns:
            str: Representación textual de los tokens
        """
        result = []
        for token in self.tokens:
            result.append(f"{token.type.name:15} {str(token.value):20} (L{token.line}:C{token.column})")
        return '\n'.join(result)
