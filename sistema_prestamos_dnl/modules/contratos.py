import customtkinter as ctk
from database.database_manager import DatabaseManager
from datetime import datetime, timedelta
import sqlite3

class ContratosFrame:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.frame_principal = ctk.CTkFrame(parent)
        self.frame_principal.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = ctk.CTkLabel(self.frame_principal, text="Registrar Nuevo Contrato", font=("Arial", 28, "bold"))
        titulo.pack(pady=20)
        
        # Formulario de contrato
        self.crear_formulario_contrato()
        
        # Lista de contratos
        self.crear_lista_contratos()
    
    def crear_formulario_contrato(self):
        """Crear formulario para registrar nuevo contrato"""
        frame_form = ctk.CTkFrame(self.frame_principal, corner_radius=10)
        frame_form.pack(pady=20, fill="x", padx=20)
        
        ctk.CTkLabel(frame_form, text="Datos del Contrato", font=("Arial", 18, "bold")).pack(pady=10)
        
        # Frame para campos (usando grid)
        frame_campos = ctk.CTkFrame(frame_form)
        frame_campos.pack(pady=10, padx=20, fill="x")
        
        # Configurar columnas del grid
        frame_campos.grid_columnconfigure(0, weight=0)
        frame_campos.grid_columnconfigure(1, weight=1)
        
        # Selección de cliente
        ctk.CTkLabel(frame_campos, text="Cliente:", font=("Arial", 14)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.cliente_combo = ctk.CTkComboBox(frame_campos, width=300, font=("Arial", 13))
        self.cliente_combo.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.cargar_clientes_combo()
        
        # Campo: Monto
        ctk.CTkLabel(frame_campos, text="Monto:", font=("Arial", 14)).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.monto_entry = ctk.CTkEntry(frame_campos, width=300, font=("Arial", 13), placeholder_text="Ej: 5000")
        self.monto_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        self.monto_entry.bind('<KeyRelease>', self.calcular_cuota)
        
        # Campo: Interés
        ctk.CTkLabel(frame_campos, text="Interés (%):", font=("Arial", 14)).grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.interes_entry = ctk.CTkEntry(frame_campos, width=300, font=("Arial", 13), placeholder_text="Ej: 12.5")
        self.interes_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        self.interes_entry.bind('<KeyRelease>', self.calcular_cuota)
        
        # Campo: Fecha Inicio
        ctk.CTkLabel(frame_campos, text="Fecha Inicio:", font=("Arial", 14)).grid(row=3, column=0, padx=10, pady=10, sticky="e")
        self.fecha_inicio_entry = ctk.CTkEntry(frame_campos, width=300, font=("Arial", 13))
        self.fecha_inicio_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.fecha_inicio_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")
        self.fecha_inicio_entry.bind('<KeyRelease>', self.calcular_fecha_vencimiento)
        
        # Campo: Número de Cuotas
        ctk.CTkLabel(frame_campos, text="Número de Cuotas:", font=("Arial", 14)).grid(row=4, column=0, padx=10, pady=10, sticky="e")
        self.num_cuotas_entry = ctk.CTkEntry(frame_campos, width=300, font=("Arial", 13), placeholder_text="Ej: 6")
        self.num_cuotas_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")
        self.num_cuotas_entry.bind('<KeyRelease>', self.calcular_cuota)
        self.num_cuotas_entry.bind('<KeyRelease>', self.calcular_fecha_vencimiento)
        
        # Campo: Fecha Vencimiento (solo lectura)
        ctk.CTkLabel(frame_campos, text="Fecha Vencimiento:", font=("Arial", 14)).grid(row=5, column=0, padx=10, pady=10, sticky="e")
        self.fecha_vencimiento_label = ctk.CTkLabel(frame_campos, text="---", font=("Arial", 13, "bold"), text_color="blue")
        self.fecha_vencimiento_label.grid(row=5, column=1, padx=10, pady=10, sticky="w")
        
        # Campo: Cuota Mensual (solo lectura)
        ctk.CTkLabel(frame_campos, text="Cuota Mensual:", font=("Arial", 14)).grid(row=6, column=0, padx=10, pady=10, sticky="e")
        self.cuota_label = ctk.CTkLabel(frame_campos, text="---", font=("Arial", 13, "bold"), text_color="green")
        self.cuota_label.grid(row=6, column=1, padx=10, pady=10, sticky="w")
        
        # Botones
        frame_botones = ctk.CTkFrame(frame_form)
        frame_botones.pack(pady=20)
        
        btn_guardar = ctk.CTkButton(frame_botones, text="Guardar Contrato", command=self.guardar_contrato, 
                                    fg_color="green", width=150, height=35, font=("Arial", 14))
        btn_guardar.pack(side="left", padx=10)
        
        btn_limpiar = ctk.CTkButton(frame_botones, text="Limpiar", command=self.limpiar_formulario, 
                                    fg_color="orange", width=150, height=35, font=("Arial", 14))
        btn_limpiar.pack(side="left", padx=10)
    
    def cargar_clientes_combo(self):
        """Cargar clientes en el combobox"""
        try:
            conn = sqlite3.connect('database/prestamos.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id_cliente, nombre, codigo FROM clientes WHERE estado = 'activo'")
            clientes = cursor.fetchall()
            conn.close()
            
            if clientes:
                self.lista_clientes = {f"{c['nombre']} ({c['codigo']})": c['id_cliente'] for c in clientes}
                self.cliente_combo.configure(values=list(self.lista_clientes.keys()))
                if self.lista_clientes:
                    self.cliente_combo.set(list(self.lista_clientes.keys())[0])
            else:
                self.cliente_combo.configure(values=["No hay clientes registrados"])
                self.cliente_combo.set("No hay clientes registrados")
        except Exception as e:
            print(f"Error cargando clientes: {e}")
            self.cliente_combo.configure(values=["Error cargando clientes"])
    
    def calcular_cuota(self, event=None):
        """Calcular cuota mensual automáticamente"""
        try:
            monto = float(self.monto_entry.get()) if self.monto_entry.get() else 0
            interes = float(self.interes_entry.get()) if self.interes_entry.get() else 0
            num_cuotas = int(self.num_cuotas_entry.get()) if self.num_cuotas_entry.get() else 1
            
            if monto > 0 and num_cuotas > 0:
                # Interés mensual
                interes_mensual = interes / 100 / 12
                # Fórmula de cuota fija
                if interes_mensual > 0:
                    cuota = monto * (interes_mensual * (1 + interes_mensual) ** num_cuotas) / ((1 + interes_mensual) ** num_cuotas - 1)
                else:
                    cuota = monto / num_cuotas
                
                self.cuota_actual = cuota
                self.cuota_label.configure(text=f"${cuota:,.2f}")
            else:
                self.cuota_label.configure(text="---")
        except:
            self.cuota_label.configure(text="Error")
    
    def calcular_fecha_vencimiento(self, event=None):
        """Calcular fecha de vencimiento automáticamente"""
        try:
            fecha_inicio = datetime.strptime(self.fecha_inicio_entry.get(), "%Y-%m-%d")
            num_cuotas = int(self.num_cuotas_entry.get()) if self.num_cuotas_entry.get() else 0
            
            if num_cuotas > 0:
                fecha_vencimiento = fecha_inicio + timedelta(days=30 * num_cuotas)
                self.fecha_vencimiento_label.configure(text=fecha_vencimiento.strftime("%Y-%m-%d"))
                self.fecha_vencimiento = fecha_vencimiento
            else:
                self.fecha_vencimiento_label.configure(text="---")
        except:
            self.fecha_vencimiento_label.configure(text="Formato: YYYY-MM-DD")
    
    def guardar_contrato(self):
        """Guardar contrato en la base de datos"""
        # Validar selección de cliente
        if not self.cliente_combo.get() or self.cliente_combo.get() == "No hay clientes registrados":
            self.mostrar_error("Error", "Seleccione un cliente válido")
            return
        
        # Validar campos
        if not self.monto_entry.get():
            self.mostrar_error("Error", "Ingrese el monto del préstamo")
            return
        
        if not self.interes_entry.get():
            self.mostrar_error("Error", "Ingrese el interés del préstamo")
            return
        
        if not self.num_cuotas_entry.get():
            self.mostrar_error("Error", "Ingrese el número de cuotas")
            return
        
        try:
            id_cliente = self.lista_clientes[self.cliente_combo.get()]
            monto = float(self.monto_entry.get())
            interes = float(self.interes_entry.get())
            num_cuotas = int(self.num_cuotas_entry.get())
            fecha_inicio = self.fecha_inicio_entry.get()
            fecha_vencimiento = self.fecha_vencimiento_label.cget("text")
            
            if fecha_vencimiento == "---":
                self.mostrar_error("Error", "La fecha de vencimiento no es válida")
                return
            
            # Calcular total
            total = monto * (1 + interes / 100)
            cuota_mensual = self.cuota_actual if hasattr(self, 'cuota_actual') else monto / num_cuotas
            
            # Generar código de contrato
            conn = sqlite3.connect('database/prestamos.db')
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(id_contrato) as max_id FROM contratos")
            ultimo = cursor.fetchone()
            nuevo_id = (ultimo[0] or 0) + 1
            codigo_contrato = f"CONT{str(nuevo_id).zfill(3)}"
            
            query = """
                INSERT INTO contratos 
                (id_cliente, codigo_contrato, monto, interes, fecha_inicio, 
                 fecha_vencimiento, numero_cuotas, cuota_mensual, monto_total)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            cursor.execute(query, (
                id_cliente, codigo_contrato, monto, interes, fecha_inicio,
                fecha_vencimiento, num_cuotas, cuota_mensual, total
            ))
            
            conn.commit()
            conn.close()
            
            self.mostrar_info("Éxito", f"Contrato {codigo_contrato} registrado correctamente")
            self.limpiar_formulario()
            self.cargar_contratos()
            
        except Exception as e:
            self.mostrar_error("Error", f"Error al guardar: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpiar campos del formulario"""
        self.monto_entry.delete(0, 'end')
        self.interes_entry.delete(0, 'end')
        self.num_cuotas_entry.delete(0, 'end')
        self.fecha_inicio_entry.delete(0, 'end')
        self.fecha_inicio_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.cuota_label.configure(text="---")
        self.fecha_vencimiento_label.configure(text="---")
        
        # Resetear combo a primer cliente
        if hasattr(self, 'lista_clientes') and self.lista_clientes:
            self.cliente_combo.set(list(self.lista_clientes.keys())[0])
    
    def crear_lista_contratos(self):
        """Crear tabla para mostrar contratos"""
        frame_lista = ctk.CTkFrame(self.frame_principal)
        frame_lista.pack(pady=20, fill="both", expand=True)
        
        # Filtros
        frame_filtros = ctk.CTkFrame(frame_lista)
        frame_filtros.pack(pady=10, fill="x", padx=10)
        
        ctk.CTkLabel(frame_filtros, text="Filtrar por estado:", font=("Arial", 13)).pack(side="left", padx=10)
        
        self.filtro_estado = ctk.CTkComboBox(frame_filtros, values=["Todos", "activo", "pagado", "moroso"], width=150)
        self.filtro_estado.pack(side="left", padx=10)
        self.filtro_estado.set("Todos")
        self.filtro_estado.bind("<<ComboboxSelected>>", lambda e: self.cargar_contratos())
        
        ctk.CTkLabel(frame_filtros, text="Buscar:", font=("Arial", 13)).pack(side="left", padx=10)
        self.buscar_entry = ctk.CTkEntry(frame_filtros, width=200, placeholder_text="Cliente o código")
        self.buscar_entry.pack(side="left", padx=10)
        self.buscar_entry.bind('<KeyRelease>', self.buscar_contrato)
        
        btn_actualizar = ctk.CTkButton(frame_filtros, text="Actualizar", command=self.cargar_contratos, width=100)
        btn_actualizar.pack(side="left", padx=10)
        
        # Frame para la tabla (scrollable)
        self.frame_tabla_container = ctk.CTkScrollableFrame(frame_lista)
        self.frame_tabla_container.pack(fill="both", expand=True, pady=10, padx=10)
        
        self.cargar_contratos()
    
    def cargar_contratos(self, busqueda=""):
        """Cargar contratos desde la base de datos"""
        # Limpiar tabla anterior
        for widget in self.frame_tabla_container.winfo_children():
            widget.destroy()
        
        estado_filtro = self.filtro_estado.get()
        
        conn = sqlite3.connect('database/prestamos.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if estado_filtro == "Todos":
            estado_cond = ""
            estado_params = []
        else:
            estado_cond = "AND c.estado = ?"
            estado_params = [estado_filtro]
        
        if busqueda:
            query = f"""
                SELECT c.codigo_contrato, cl.nombre, c.monto, c.interes, 
                       c.fecha_inicio, c.fecha_vencimiento, c.numero_cuotas, 
                       c.cuota_mensual, c.estado
                FROM contratos c
                JOIN clientes cl ON c.id_cliente = cl.id_cliente
                WHERE (cl.nombre LIKE ? OR c.codigo_contrato LIKE ?)
                {estado_cond}
                ORDER BY c.fecha_creacion DESC
            """
            params = [f'%{busqueda}%', f'%{busqueda}%'] + estado_params
        else:
            query = f"""
                SELECT c.codigo_contrato, cl.nombre, c.monto, c.interes, 
                       c.fecha_inicio, c.fecha_vencimiento, c.numero_cuotas, 
                       c.cuota_mensual, c.estado
                FROM contratos c
                JOIN clientes cl ON c.id_cliente = cl.id_cliente
                WHERE 1=1 {estado_cond}
                ORDER BY c.fecha_creacion DESC
            """
            params = estado_params
        
        cursor.execute(query, params)
        contratos = cursor.fetchall()
        conn.close()
        
        if not contratos:
            ctk.CTkLabel(self.frame_tabla_container, text="No hay contratos registrados", font=("Arial", 14)).pack(pady=20)
            return
        
        # Encabezados
        headers = ["Código", "Cliente", "Monto", "Interés", "Inicio", "Vencimiento", "Cuotas", "Cuota Mensual", "Estado"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(self.frame_tabla_container, text=header, font=("Arial", 13, "bold"))
            label.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
        
        # Datos
        for row, contrato in enumerate(contratos, start=1):
            ctk.CTkLabel(self.frame_tabla_container, text=contrato['codigo_contrato'], font=("Arial", 12)).grid(row=row, column=0, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=contrato['nombre'], font=("Arial", 12)).grid(row=row, column=1, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=f"${contrato['monto']:,.2f}", font=("Arial", 12)).grid(row=row, column=2, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=f"{contrato['interes']}%", font=("Arial", 12)).grid(row=row, column=3, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=contrato['fecha_inicio'], font=("Arial", 12)).grid(row=row, column=4, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=contrato['fecha_vencimiento'], font=("Arial", 12)).grid(row=row, column=5, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=str(contrato['numero_cuotas']), font=("Arial", 12)).grid(row=row, column=6, padx=5, pady=2)
            ctk.CTkLabel(self.frame_tabla_container, text=f"${contrato['cuota_mensual']:,.2f}", font=("Arial", 12)).grid(row=row, column=7, padx=5, pady=2)
            
            # Estado con color
            estado_color = "green" if contrato['estado'] == 'activo' else ("orange" if contrato['estado'] == 'moroso' else "blue")
            estado = ctk.CTkLabel(self.frame_tabla_container, text=contrato['estado'], font=("Arial", 12), text_color=estado_color)
            estado.grid(row=row, column=8, padx=5, pady=2)
        
        # Configurar columnas para que se expandan
        for i in range(len(headers)):
            self.frame_tabla_container.grid_columnconfigure(i, weight=1)
    
    def buscar_contrato(self, event):
        """Buscar contrato en tiempo real"""
        busqueda = self.buscar_entry.get()
        self.cargar_contratos(busqueda)
    
    def mostrar_error(self, titulo, mensaje):
        """Mostrar mensaje de error"""
        dialog = ctk.CTkInputDialog(text=mensaje, title=titulo)
        dialog.destroy()
        # Usar messagebox simple
        import tkinter.messagebox as messagebox
        messagebox.showerror(titulo, mensaje)
    
    def mostrar_info(self, titulo, mensaje):
        """Mostrar mensaje de información"""
        import tkinter.messagebox as messagebox
        messagebox.showinfo(titulo, mensaje)