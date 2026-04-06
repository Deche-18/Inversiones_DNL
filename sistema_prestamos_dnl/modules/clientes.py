import customtkinter as ctk
from database.database_manager import DatabaseManager

class ClientesFrame:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.frame_principal = ctk.CTkFrame(parent)
        self.frame_principal.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = ctk.CTkLabel(self.frame_principal, text="Gestión de Clientes", font=("Arial", 28, "bold"))
        titulo.pack(pady=20)
        
        # Frame para formulario de nuevo cliente
        self.crear_formulario_cliente()
        
        # Frame para lista de clientes
        self.crear_lista_clientes()
    
    def crear_formulario_cliente(self):
        """Crear formulario para registrar nuevo cliente"""
        frame_form = ctk.CTkFrame(self.frame_principal)
        frame_form.pack(pady=20, fill="x")
        
        ctk.CTkLabel(frame_form, text="Registrar Nuevo Cliente", font=("Arial", 18, "bold")).pack(pady=10)
        
        # Frame para campos
        frame_campos = ctk.CTkFrame(frame_form)
        frame_campos.pack(pady=10, padx=20, fill="x")
        
        # Configurar grid para campos
        campos = [
            ("Código:", "codigo"),
            ("Nombre Completo:", "nombre"),
            ("Identificación:", "identificacion"),
            ("Teléfono:", "telefono"),
            ("Dirección:", "direccion"),
            ("Email:", "email")
        ]
        
        self.entries = {}
        
        for i, (label, key) in enumerate(campos):
            ctk.CTkLabel(frame_campos, text=label).grid(row=i, column=0, padx=10, pady=5, sticky="e")
            entry = ctk.CTkEntry(frame_campos, width=300)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.entries[key] = entry
        
        # Botones
        frame_botones = ctk.CTkFrame(frame_form)
        frame_botones.pack(pady=10)
        
        btn_guardar = ctk.CTkButton(frame_botones, text="Guardar Cliente", command=self.guardar_cliente, fg_color="green")
        btn_guardar.pack(side="left", padx=10)
        
        btn_limpiar = ctk.CTkButton(frame_botones, text="Limpiar", command=self.limpiar_formulario, fg_color="orange")
        btn_limpiar.pack(side="left", padx=10)
    
    def crear_lista_clientes(self):
        """Crear tabla para mostrar clientes registrados"""
        frame_lista = ctk.CTkFrame(self.frame_principal)
        frame_lista.pack(pady=20, fill="both", expand=True)
        
        # Barra de búsqueda
        frame_buscar = ctk.CTkFrame(frame_lista)
        frame_buscar.pack(pady=10, fill="x")
        
        ctk.CTkLabel(frame_buscar, text="Buscar:").pack(side="left", padx=10)
        self.buscar_entry = ctk.CTkEntry(frame_buscar, width=300)
        self.buscar_entry.pack(side="left", padx=10)
        self.buscar_entry.bind('<KeyRelease>', self.buscar_cliente)
        
        btn_actualizar = ctk.CTkButton(frame_buscar, text="Actualizar", command=self.cargar_clientes)
        btn_actualizar.pack(side="left", padx=10)
        
        # Frame para la tabla
        self.frame_tabla = ctk.CTkFrame(frame_lista)
        self.frame_tabla.pack(fill="both", expand=True, pady=10)
        
        self.cargar_clientes()
    
    def cargar_clientes(self, busqueda=""):
        """Cargar clientes desde la base de datos"""
        # Limpiar tabla anterior
        for widget in self.frame_tabla.winfo_children():
            widget.destroy()
        
        if busqueda:
            query = """
                SELECT codigo, nombre, identificacion, telefono, email, fecha_registro
                FROM clientes 
                WHERE nombre LIKE ? OR identificacion LIKE ? OR codigo LIKE ?
                ORDER BY fecha_registro DESC
            """
            params = (f'%{busqueda}%', f'%{busqueda}%', f'%{busqueda}%')
        else:
            query = "SELECT codigo, nombre, identificacion, telefono, email, fecha_registro FROM clientes ORDER BY fecha_registro DESC"
            params = None
        
        clientes = self.db.ejecutar_consulta(query, params)
        
        if not clientes:
            ctk.CTkLabel(self.frame_tabla, text="No hay clientes registrados").pack(pady=20)
            return
        
        # Encabezados
        headers = ["Código", "Nombre", "Identificación", "Teléfono", "Email", "Fecha Registro"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(self.frame_tabla, text=header, font=("Arial", 14, "bold"))
            label.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
        
        # Datos
        for row, cliente in enumerate(clientes, start=1):
            ctk.CTkLabel(self.frame_tabla, text=cliente['codigo']).grid(row=row, column=0, padx=10, pady=2)
            ctk.CTkLabel(self.frame_tabla, text=cliente['nombre']).grid(row=row, column=1, padx=10, pady=2)
            ctk.CTkLabel(self.frame_tabla, text=cliente['identificacion']).grid(row=row, column=2, padx=10, pady=2)
            ctk.CTkLabel(self.frame_tabla, text=cliente['telefono']).grid(row=row, column=3, padx=10, pady=2)
            ctk.CTkLabel(self.frame_tabla, text=cliente['email']).grid(row=row, column=4, padx=10, pady=2)
            ctk.CTkLabel(self.frame_tabla, text=cliente['fecha_registro']).grid(row=row, column=5, padx=10, pady=2)
    
    def guardar_cliente(self):
        """Guardar nuevo cliente en la base de datos"""
        datos = {key: entry.get() for key, entry in self.entries.items()}
        
        # Validar campos requeridos
        if not datos['nombre'] or not datos['identificacion']:
            ctk.CTkMessagebox.show_error("Error", "Nombre e identificación son requeridos")
            return
        
        # Verificar si ya existe
        existe = self.db.ejecutar_consulta(
            "SELECT id_cliente FROM clientes WHERE identificacion = ?",
            (datos['identificacion'],)
        )
        
        if existe:
            ctk.CTkMessagebox.show_error("Error", "Ya existe un cliente con esta identificación")
            return
        
        # Insertar cliente
        query = """
            INSERT INTO clientes (codigo, nombre, identificacion, telefono, direccion, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        
        if not datos['codigo']:
            # Generar código automático
            ultimo = self.db.ejecutar_consulta("SELECT MAX(id_cliente) as max_id FROM clientes")
            nuevo_id = (ultimo[0]['max_id'] or 0) + 1
            datos['codigo'] = f"CLI{str(nuevo_id).zfill(3)}"
        
        resultado = self.db.ejecutar_consulta(query, (
            datos['codigo'], datos['nombre'], datos['identificacion'],
            datos['telefono'], datos['direccion'], datos['email']
        ))
        
        if resultado:
            ctk.CTkMessagebox.show_info("Éxito", "Cliente registrado correctamente")
            self.limpiar_formulario()
            self.cargar_clientes()
        else:
            ctk.CTkMessagebox.show_error("Error", "Error al guardar el cliente")
    
    def limpiar_formulario(self):
        """Limpiar campos del formulario"""
        for entry in self.entries.values():
            entry.delete(0, 'end')
    
    def buscar_cliente(self, event):
        """Buscar cliente en tiempo real"""
        busqueda = self.buscar_entry.get()
        self.cargar_clientes(busqueda)