import sqlite3
from datetime import datetime, timedelta
import os

class DatabaseManager:
    def __init__(self, db_name="database/prestamos.db"):
        self.db_name = db_name
        self.connection = None
        self.cursor = None
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(db_name), exist_ok=True)
        self.crear_base_datos()
    
    def conectar(self):
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        return self.connection, self.cursor
    
    def desconectar(self):
        if self.connection:
            self.connection.close()
    
    def crear_base_datos(self):
        """Crear todas las tablas necesarias"""
        conn, cursor = self.conectar()
        
        # Tabla de clientes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE,
                nombre TEXT NOT NULL,
                identificacion TEXT UNIQUE,
                telefono TEXT,
                direccion TEXT,
                email TEXT,
                fecha_registro DATE DEFAULT CURRENT_DATE,
                estado TEXT DEFAULT 'activo'
            )
        ''')
        
        # Tabla de contratos/préstamos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contratos (
                id_contrato INTEGER PRIMARY KEY AUTOINCREMENT,
                id_cliente INTEGER NOT NULL,
                codigo_contrato TEXT UNIQUE,
                monto DECIMAL(12,2) NOT NULL,
                interes DECIMAL(5,2) NOT NULL,
                fecha_inicio DATE NOT NULL,
                fecha_vencimiento DATE NOT NULL,
                numero_cuotas INTEGER NOT NULL,
                cuota_mensual DECIMAL(12,2),
                monto_total DECIMAL(12,2),
                estado TEXT DEFAULT 'activo',
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
            )
        ''')
        
        # Tabla de pagos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pagos (
                id_pago INTEGER PRIMARY KEY AUTOINCREMENT,
                id_contrato INTEGER NOT NULL,
                fecha_pago DATE NOT NULL,
                monto_pagado DECIMAL(12,2) NOT NULL,
                cuota_numero INTEGER NOT NULL,
                saldo_restante DECIMAL(12,2),
                metodo_pago TEXT DEFAULT 'efectivo',
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_contrato) REFERENCES contratos(id_contrato)
            )
        ''')
        
        # Insertar algunos datos de ejemplo
        self.insertar_datos_ejemplo(cursor)
        
        conn.commit()
        self.desconectar()
        print("✅ Base de datos creada exitosamente")
    
    def insertar_datos_ejemplo(self, cursor):
        """Insertar datos de ejemplo"""
        # Verificar si ya hay datos
        cursor.execute("SELECT COUNT(*) FROM clientes")
        if cursor.fetchone()[0] > 0:
            return
        
        # Clientes de ejemplo
        clientes = [
            ("CLI001", "Juan Pérez", "12345678", "555-0101", "Calle 123", "juan@email.com"),
            ("CLI002", "María González", "87654321", "555-0102", "Avenida 456", "maria@email.com"),
            ("CLI003", "Carlos López", "11223344", "555-0103", "Boulevard 789", "carlos@email.com")
        ]
        
        for cliente in clientes:
            cursor.execute('''
                INSERT OR IGNORE INTO clientes (codigo, nombre, identificacion, telefono, direccion, email)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', cliente)
        
        # Contratos de ejemplo
        contratos = [
            (1, "CONT001", 5000, 12.5, "2024-01-01", "2024-06-01", 6),
            (2, "CONT002", 10000, 15, "2024-01-15", "2025-01-15", 12),
            (3, "CONT003", 3000, 10, "2023-10-01", "2024-01-01", 3)
        ]
        
        for contrato in contratos:
            cursor.execute('''
                INSERT OR IGNORE INTO contratos 
                (id_cliente, codigo_contrato, monto, interes, fecha_inicio, fecha_vencimiento, numero_cuotas)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', contrato)
    
    def ejecutar_consulta(self, query, params=None):
        """Ejecutar una consulta y retornar resultados"""
        conn, cursor = self.conectar()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                resultados = cursor.fetchall()
                return resultados
            else:
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error en consulta: {e}")
            return None
        finally:
            self.desconectar()