import customtkinter as ctk
from modules.clientes import ClientesFrame
from modules.contratos import ContratosFrame
from modules.pagos import PagosFrame
from modules.reportes import ReportesFrame
import sqlite3
from datetime import datetime, timedelta
import os

# Configurar tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SistemaPrestamosDNL:
    def __init__(self):
        self.ventana = ctk.CTk()
        self.ventana.title("Inversiones & Variedades DNL")
        self.ventana.geometry("1200x700")
        
        # Frame principal
        self.frame_principal = ctk.CTkFrame(self.ventana)
        self.frame_principal.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear menú lateral
        self.crear_menu_lateral()
        
        # Frame para contenido dinámico
        self.frame_contenido = ctk.CTkFrame(self.frame_principal)
        self.frame_contenido.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=10)
        
        # Mostrar dashboard por defecto
        self.mostrar_dashboard()
        
    def crear_menu_lateral(self):
        """Crear menú lateral con botones"""
        frame_menu = ctk.CTkFrame(self.frame_principal, width=250, corner_radius=10)
        frame_menu.pack(side="left", fill="y", padx=(0, 10), pady=10)
        frame_menu.pack_propagate(False)
        
        # Título del menú
        titulo = ctk.CTkLabel(frame_menu, text="Sistema de Préstamos", font=("Arial", 20, "bold"))
        titulo.pack(pady=20)
        
        subtitulo = ctk.CTkLabel(frame_menu, text="Inversiones & Variedades DNL", font=("Arial", 12))
        subtitulo.pack(pady=(0, 30))
        
        # Botones del menú
        botones = [
            ("📊 Dashboard", self.mostrar_dashboard),
            ("👥 Clientes", self.mostrar_clientes),
            ("📄 Contratos", self.mostrar_contratos),
            ("💰 Pagos", self.mostrar_pagos),
            ("📈 Reportes", self.mostrar_reportes),
            ("🚪 Salir", self.salir)
        ]
        
        for texto, comando in botones:
            btn = ctk.CTkButton(frame_menu, text=texto, command=comando, height=40, font=("Arial", 14))
            btn.pack(pady=5, padx=20, fill="x")
    
    def limpiar_contenido(self):
        """Limpiar el frame de contenido"""
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()
    
    def mostrar_dashboard(self):
        """Mostrar dashboard principal"""
        self.limpiar_contenido()
        
        # Título
        titulo = ctk.CTkLabel(self.frame_contenido, text="Dashboard", font=("Arial", 28, "bold"))
        titulo.pack(pady=20)
        
        # Frame para estadísticas
        frame_stats = ctk.CTkFrame(self.frame_contenido)
        frame_stats.pack(pady=20, padx=20, fill="x")
        
        # Conectar a la base de datos
        conn = sqlite3.connect('database/prestamos.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Contar clientes
        cursor.execute("SELECT COUNT(*) as total FROM clientes")
        total_clientes = cursor.fetchone()['total']
        
        # Contar contratos activos
        cursor.execute("SELECT COUNT(*) as total FROM contratos WHERE estado = 'activo'")
        total_contratos = cursor.fetchone()['total']
        
        # Calcular monto total prestado
        cursor.execute("SELECT SUM(monto) as total FROM contratos WHERE estado = 'activo'")
        total_monto = cursor.fetchone()['total']
        if total_monto is None:
            total_monto = 0
        
        # Crear tarjetas
        self.crear_tarjeta(frame_stats, "Total Clientes", str(total_clientes), "👥", 0)
        self.crear_tarjeta(frame_stats, "Contratos Activos", str(total_contratos), "📄", 1)
        self.crear_tarjeta(frame_stats, "Monto Prestado", f"${total_monto:,.2f}", "💰", 2)
        
        # Últimos contratos
        frame_ultimos = ctk.CTkFrame(self.frame_contenido)
        frame_ultimos.pack(pady=20, padx=20, fill="both", expand=True)
        
        label_ultimos = ctk.CTkLabel(frame_ultimos, text="Últimos Contratos Registrados", font=("Arial", 18, "bold"))
        label_ultimos.pack(pady=10)
        
        # Tabla de últimos contratos
        cursor.execute("""
            SELECT c.codigo_contrato, cl.nombre, c.monto, c.fecha_inicio, c.estado
            FROM contratos c
            JOIN clientes cl ON c.id_cliente = cl.id_cliente
            ORDER BY c.fecha_creacion DESC
            LIMIT 5
        """)
        ultimos = cursor.fetchall()
        conn.close()
        
        if ultimos:
            self.crear_tabla_contratos(frame_ultimos, ultimos)
        else:
            ctk.CTkLabel(frame_ultimos, text="No hay contratos registrados").pack(pady=20)
    
    def crear_tarjeta(self, parent, titulo, valor, icono, columna):
        """Crear una tarjeta de estadística"""
        # Configurar columnas del grid en el parent
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        parent.grid_columnconfigure(2, weight=1)
        
        frame = ctk.CTkFrame(parent)
        frame.grid(row=0, column=columna, padx=10, pady=10, sticky="nsew")
        
        label_icono = ctk.CTkLabel(frame, text=icono, font=("Arial", 40))
        label_icono.pack(pady=(10, 0))
        
        label_valor = ctk.CTkLabel(frame, text=valor, font=("Arial", 24, "bold"))
        label_valor.pack()
        
        label_titulo = ctk.CTkLabel(frame, text=titulo, font=("Arial", 12))
        label_titulo.pack(pady=(0, 10))
    
    def crear_tabla_contratos(self, parent, datos):
        """Crear tabla para mostrar contratos usando solo grid"""
        # Crear un frame interno para la tabla
        frame_tabla = ctk.CTkFrame(parent)
        frame_tabla.pack(fill="both", expand=True, pady=10)
        
        # Encabezados
        headers = ["Código", "Cliente", "Monto", "Fecha Inicio", "Estado"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(frame_tabla, text=header, font=("Arial", 14, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
        
        # Datos
        for row, contrato in enumerate(datos, start=1):
            ctk.CTkLabel(frame_tabla, text=contrato['codigo_contrato']).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(frame_tabla, text=contrato['nombre']).grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(frame_tabla, text=f"${contrato['monto']:,.2f}").grid(row=row, column=2, padx=5, pady=2)
            ctk.CTkLabel(frame_tabla, text=contrato['fecha_inicio']).grid(row=row, column=3, padx=5, pady=2)
            
            estado_color = "green" if contrato['estado'] == 'activo' else "red"
            estado = ctk.CTkLabel(frame_tabla, text=contrato['estado'], text_color=estado_color)
            estado.grid(row=row, column=4, padx=5, pady=2)
        
        # Configurar columnas para que se expandan
        for i in range(len(headers)):
            frame_tabla.grid_columnconfigure(i, weight=1)
    
    def mostrar_clientes(self):
        """Mostrar módulo de clientes"""
        self.limpiar_contenido()
        ClientesFrame(self.frame_contenido)
    
    def mostrar_contratos(self):
        """Mostrar módulo de contratos"""
        self.limpiar_contenido()
        ContratosFrame(self.frame_contenido)
    
    def mostrar_pagos(self):
        """Mostrar módulo de pagos"""
        self.limpiar_contenido()
        PagosFrame(self.frame_contenido)
    
    def mostrar_reportes(self):
        """Mostrar módulo de reportes"""
        self.limpiar_contenido()
        ReportesFrame(self.frame_contenido)
    
    def salir(self):
        """Salir de la aplicación"""
        self.ventana.quit()
        self.ventana.destroy()
    
    def ejecutar(self):
        self.ventana.mainloop()

if __name__ == "__main__":
    # Crear directorio database si no existe
    if not os.path.exists("database"):
        os.makedirs("database")
    
    app = SistemaPrestamosDNL()
    app.ejecutar()