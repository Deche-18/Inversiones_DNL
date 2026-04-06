import customtkinter as ctk
from database.database_manager import DatabaseManager
from datetime import datetime

class ReportesFrame:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.frame_principal = ctk.CTkFrame(parent)
        self.frame_principal.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = ctk.CTkLabel(self.frame_principal, text="Reportes y Estadísticas", font=("Arial", 28, "bold"))
        titulo.pack(pady=20)
        
        # Pestañas para diferentes reportes
        self.tabview = ctk.CTkTabview(self.frame_principal)
        self.tabview.pack(fill="both", expand=True, pady=10)
        
        self.tabview.add("Resumen General")
        self.tabview.add("Contratos por Estado")
        self.tabview.add("Morosidad")
        self.tabview.add("Cartera por Cliente")
        
        self.crear_resumen_general()
        self.crear_contratos_estado()
        self.crear_reporte_morosidad()
        self.crear_cartera_cliente()
    
    def crear_resumen_general(self):
        """Crear reporte de resumen general"""
        frame = self.tabview.tab("Resumen General")
        
        # Estadísticas principales
        frame_stats = ctk.CTkFrame(frame)
        frame_stats.pack(pady=20, padx=20, fill="x")
        
        # Obtener datos
        total_clientes = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM clientes")[0]['total']
        total_contratos = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM contratos")[0]['total']
        
        contratos_activos = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM contratos WHERE estado = 'activo'")[0]['total']
        contratos_pagados = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM contratos WHERE estado = 'pagado'")[0]['total']
        contratos_morosos = self.db.ejecutar_consulta("SELECT COUNT(*) as total FROM contratos WHERE estado = 'moroso'")[0]['total']
        
        monto_prestado = self.db.ejecutar_consulta("SELECT SUM(monto) as total FROM contratos")[0]['total'] or 0
        monto_recuperado = self.db.ejecutar_consulta("SELECT SUM(monto_pagado) as total FROM pagos")[0]['total'] or 0
        
        # Mostrar tarjetas
        stats = [
            ("Total Clientes", str(total_clientes), "👥"),
            ("Total Contratos", str(total_contratos), "📄"),
            ("Contratos Activos", str(contratos_activos), "✅", "green"),
            ("Contratos Pagados", str(contratos_pagados), "💰", "blue"),
            ("Contratos Morosos", str(contratos_morosos), "⚠️", "red"),
            ("Monto Prestado", f"${monto_prestado:,.2f}", "💵"),
            ("Monto Recuperado", f"${monto_recuperado:,.2f}", "💸"),
            ("Porcentaje Recuperado", f"{(monto_recuperado/monto_prestado*100) if monto_prestado > 0 else 0:.1f}%", "📊")
        ]
        
        # Organizar en grid
        for i, (label, valor, icono, *color) in enumerate(stats):
            frame_card = ctk.CTkFrame(frame_stats)
            frame_card.grid(row=i//4, column=i%4, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(frame_card, text=icono, font=("Arial", 30)).pack(pady=(10, 0))
            
            label_valor = ctk.CTkLabel(frame_card, text=valor, font=("Arial", 20, "bold"))
            if color:
                label_valor.configure(text_color=color[0])
            label_valor.pack()
            
            ctk.CTkLabel(frame_card, text=label, font=("Arial", 12)).pack(pady=(0, 10))
        
        frame_stats.grid_columnconfigure(list(range(4)), weight=1)
    
    def crear_contratos_estado(self):
        """Crear reporte de contratos por estado"""
        frame = self.tabview.tab("Contratos por Estado")
        
        # Botones de filtro
        frame_filtros = ctk.CTkFrame(frame)
        frame_filtros.pack(pady=10, fill="x")
        
        ctk.CTkLabel(frame_filtros, text="Filtrar por estado:").pack(side="left", padx=10)
        
        self.filtro_estado_reporte = ctk.CTkComboBox(frame_filtros, values=["Todos", "activo", "pagado", "moroso"], width=150, command=self.cargar_contratos_reporte)
        self.filtro_estado_reporte.set("Todos")
        self.filtro_estado_reporte.pack(side="left", padx=10)
        
        # Tabla de contratos
        self.frame_tabla_contratos = ctk.CTkFrame(frame)
        self.frame_tabla_contratos.pack(fill="both", expand=True, pady=10)
        
        self.cargar_contratos_reporte()
    
    def cargar_contratos_reporte(self, event=None):
        """Cargar contratos para el reporte"""
        for widget in self.frame_tabla_contratos.winfo_children():
            widget.destroy()
        
        estado_filtro = self.filtro_estado_reporte.get()
        
        if estado_filtro == "Todos":
            estado_cond = ""
        else:
            estado_cond = f"WHERE c.estado = '{estado_filtro}'"
        
        query = f"""
            SELECT c.codigo_contrato, cl.nombre, c.monto, c.interes, 
                   c.fecha_inicio, c.fecha_vencimiento, c.estado,
                   COALESCE(SUM(p.monto_pagado), 0) as pagado
            FROM contratos c
            JOIN clientes cl ON c.id_cliente = cl.id_cliente
            LEFT JOIN pagos p ON c.id_contrato = p.id_contrato
            {estado_cond}
            GROUP BY c.id_contrato
            ORDER BY c.fecha_creacion DESC
        """
        
        contratos = self.db.ejecutar_consulta(query)
        
        if not contratos:
            ctk.CTkLabel(self.frame_tabla_contratos, text="No hay contratos para mostrar").pack(pady=20)
            return
        
        # Encabezados
        headers = ["Código", "Cliente", "Monto", "Interés", "Inicio", "Vencimiento", "Pagado", "Saldo", "Estado"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(self.frame_tabla_contratos, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
        
        # Datos
        for row, contrato in enumerate(contratos, start=1):
            saldo = contrato['monto'] - contrato['pagado']
            
            ctk.CTkLabel(self.frame_tabla_contratos, text=contrato['codigo_contrato']).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=contrato['nombre']).grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=f"${contrato['monto']:,.2f}").grid(row=row, column=2, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=f"{contrato['interes']}%").grid(row=row, column=3, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=contrato['fecha_inicio']).grid(row=row, column=4, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=contrato['fecha_vencimiento']).grid(row=row, column=5, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=f"${contrato['pagado']:,.2f}").grid(row=row, column=6, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_contratos, text=f"${saldo:,.2f}").grid(row=row, column=7, padx=5, pady=2)
            
            estado_color = "green" if contrato['estado'] == 'activo' else ("orange" if contrato['estado'] == 'moroso' else "blue")
            estado = ctk.CTkLabel(self.frame_tabla_contratos, text=contrato['estado'], text_color=estado_color)
            estado.grid(row=row, column=8, padx=5, pady=2)
    
    def crear_reporte_morosidad(self):
        """Crear reporte de clientes en mora"""
        frame = self.tabview.tab("Morosidad")
        
        ctk.CTkLabel(frame, text="Clientes en Mora", font=("Arial", 20, "bold")).pack(pady=10)
        
        # Tabla de morosos
        self.frame_morosos = ctk.CTkFrame(frame)
        self.frame_morosos.pack(fill="both", expand=True, pady=10)
        
        query = """
            SELECT cl.nombre, cl.telefono, c.codigo_contrato, c.monto, 
                   c.fecha_vencimiento, c.cuota_mensual,
                   julianday('now') - julianday(c.fecha_vencimiento) as dias_mora
            FROM contratos c
            JOIN clientes cl ON c.id_cliente = cl.id_cliente
            WHERE c.estado = 'moroso' OR (c.estado = 'activo' AND julianday('now') > julianday(c.fecha_vencimiento))
            ORDER BY dias_mora DESC
        """
        
        morosos = self.db.ejecutar_consulta(query)
        
        if not morosos:
            ctk.CTkLabel(self.frame_morosos, text="No hay clientes en mora", font=("Arial", 16)).pack(pady=50)
            return
        
        # Encabezados
        headers = ["Cliente", "Teléfono", "Contrato", "Monto", "Vencimiento", "Cuota", "Días Mora"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(self.frame_morosos, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
        
        # Datos
        for row, moroso in enumerate(morosos, start=1):
            ctk.CTkLabel(self.frame_morosos, text=moroso['nombre']).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.frame_morosos, text=moroso['telefono'] or "---").grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(self.frame_morosos, text=moroso['codigo_contrato']).grid(row=row, column=2, padx=5, pady=2)
            ctk.CTkLabel(self.frame_morosos, text=f"${moroso['monto']:,.2f}").grid(row=row, column=3, padx=5, pady=2)
            ctk.CTkLabel(self.frame_morosos, text=moroso['fecha_vencimiento']).grid(row=row, column=4, padx=5, pady=2)
            ctk.CTkLabel(self.frame_morosos, text=f"${moroso['cuota_mensual']:,.2f}").grid(row=row, column=5, padx=5, pady=2)
            
            dias = int(moroso['dias_mora'])
            color = "red" if dias > 30 else "orange"
            ctk.CTkLabel(self.frame_morosos, text=f"{dias} días", text_color=color).grid(row=row, column=6, padx=5, pady=2)
    
    def crear_cartera_cliente(self):
        """Crear reporte de cartera por cliente"""
        frame = self.tabview.tab("Cartera por Cliente")
        
        # Buscador
        frame_buscar = ctk.CTkFrame(frame)
        frame_buscar.pack(pady=10, fill="x")
        
        ctk.CTkLabel(frame_buscar, text="Buscar cliente:").pack(side="left", padx=10)
        self.buscar_cliente_entry = ctk.CTkEntry(frame_buscar, width=300)
        self.buscar_cliente_entry.pack(side="left", padx=10)
        self.buscar_cliente_entry.bind('<KeyRelease>', self.cargar_cartera_cliente)
        
        # Tabla de cartera
        self.frame_cartera = ctk.CTkFrame(frame)
        self.frame_cartera.pack(fill="both", expand=True, pady=10)
        
        self.cargar_cartera_cliente()
    
    def cargar_cartera_cliente(self, event=None):
        """Cargar cartera por cliente"""
        for widget in self.frame_cartera.winfo_children():
            widget.destroy()
        
        busqueda = self.buscar_cliente_entry.get()
        
        if busqueda:
            query = """
                SELECT cl.nombre, cl.identificacion, cl.telefono,
                       COUNT(c.id_contrato) as total_contratos,
                       SUM(c.monto) as total_prestado,
                       COALESCE(SUM(p.monto_pagado), 0) as total_pagado
                FROM clientes cl
                LEFT JOIN contratos c ON cl.id_cliente = c.id_cliente
                LEFT JOIN pagos p ON c.id_contrato = p.id_contrato
                WHERE cl.nombre LIKE ? OR cl.identificacion LIKE ?
                GROUP BY cl.id_cliente
                ORDER BY total_prestado DESC
            """
            params = (f'%{busqueda}%', f'%{busqueda}%')
        else:
            query = """
                SELECT cl.nombre, cl.identificacion, cl.telefono,
                       COUNT(c.id_contrato) as total_contratos,
                       SUM(c.monto) as total_prestado,
                       COALESCE(SUM(p.monto_pagado), 0) as total_pagado
                FROM clientes cl
                LEFT JOIN contratos c ON cl.id_cliente = c.id_cliente
                LEFT JOIN pagos p ON c.id_contrato = p.id_contrato
                GROUP BY cl.id_cliente
                ORDER BY total_prestado DESC
            """
            params = None
        
        clientes = self.db.ejecutar_consulta(query, params)
        
        if not clientes:
            ctk.CTkLabel(self.frame_cartera, text="No se encontraron clientes").pack(pady=20)
            return
        
        # Encabezados
        headers = ["Cliente", "Identificación", "Teléfono", "Contratos", "Total Prestado", "Total Pagado", "Saldo"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(self.frame_cartera, text=header, font=("Arial", 12, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
        
        # Datos
        for row, cliente in enumerate(clientes, start=1):
            saldo = cliente['total_prestado'] - cliente['total_pagado']
            
            ctk.CTkLabel(self.frame_cartera, text=cliente['nombre']).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.frame_cartera, text=cliente['identificacion'] or "---").grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(self.frame_cartera, text=cliente['telefono'] or "---").grid(row=row, column=2, padx=5, pady=2)
            ctk.CTkLabel(self.frame_cartera, text=str(cliente['total_contratos'])).grid(row=row, column=3, padx=5, pady=2)
            ctk.CTkLabel(self.frame_cartera, text=f"${cliente['total_prestado']:,.2f}").grid(row=row, column=4, padx=5, pady=2)
            ctk.CTkLabel(self.frame_cartera, text=f"${cliente['total_pagado']:,.2f}").grid(row=row, column=5, padx=5, pady=2)
            
            saldo_color = "red" if saldo > 0 else "green"
            ctk.CTkLabel(self.frame_cartera, text=f"${saldo:,.2f}", text_color=saldo_color).grid(row=row, column=6, padx=5, pady=2)