import customtkinter as ctk
from database.database_manager import DatabaseManager
from datetime import datetime
import sqlite3
import tkinter.messagebox as messagebox

class PagosFrame:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.frame_principal = ctk.CTkFrame(parent)
        self.frame_principal.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = ctk.CTkLabel(self.frame_principal, text="Registro de Pagos", font=("Arial", 28, "bold"))
        titulo.pack(pady=20)
        
        # Selección de contrato
        self.crear_seleccion_contrato()
        
        # Información del contrato
        self.crear_info_contrato()
        
        # Registrar pago
        self.crear_registro_pago()
        
        # Historial de pagos
        self.crear_historial_pagos()
    
    def crear_seleccion_contrato(self):
        """Crear selector de contrato"""
        frame_sel = ctk.CTkFrame(self.frame_principal, corner_radius=10)
        frame_sel.pack(pady=10, fill="x", padx=20)
        
        ctk.CTkLabel(frame_sel, text="Seleccionar Contrato:", font=("Arial", 16, "bold")).pack(side="left", padx=20, pady=15)
        
        self.contrato_combo = ctk.CTkComboBox(frame_sel, width=500, font=("Arial", 13), command=self.cargar_info_contrato)
        self.contrato_combo.pack(side="left", padx=20, pady=15)
        
        btn_refrescar = ctk.CTkButton(frame_sel, text="🔄 Refrescar", command=self.cargar_contratos_combo, width=100)
        btn_refrescar.pack(side="left", padx=10, pady=15)
        
        # Cargar contratos
        self.cargar_contratos_combo()
    
    def cargar_contratos_combo(self):
        """Cargar contratos activos en el combobox"""
        try:
            conn = sqlite3.connect('database/prestamos.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Obtener contratos activos (no pagados)
            cursor.execute("""
                SELECT c.id_contrato, c.codigo_contrato, cl.nombre, c.monto_total, c.monto,
                       COALESCE(SUM(p.monto_pagado), 0) as total_pagado
                FROM contratos c
                JOIN clientes cl ON c.id_cliente = cl.id_cliente
                LEFT JOIN pagos p ON c.id_contrato = p.id_contrato
                WHERE c.estado != 'pagado'
                GROUP BY c.id_contrato
                ORDER BY c.fecha_creacion DESC
            """)
            
            contratos = cursor.fetchall()
            conn.close()
            
            # Limpiar el combobox
            self.contrato_combo.set("")
            
            if contratos:
                # Crear lista de opciones con formato amigable
                opciones = []
                self.lista_contratos = {}
                
                for c in contratos:
                    saldo = c['monto'] - c['total_pagado']
                    if saldo > 0:  # Solo mostrar contratos con saldo pendiente
                        texto = f"{c['codigo_contrato']} - {c['nombre']} (Saldo: ${saldo:,.2f})"
                        opciones.append(texto)
                        self.lista_contratos[texto] = c['id_contrato']
                
                if opciones:
                    self.contrato_combo.configure(values=opciones)
                    self.contrato_combo.set(opciones[0])
                    self.cargar_info_contrato()  # Cargar información del primer contrato
                else:
                    self.contrato_combo.configure(values=["No hay contratos con saldo pendiente"])
                    self.contrato_combo.set("No hay contratos con saldo pendiente")
                    self.limpiar_info_contrato()
            else:
                self.contrato_combo.configure(values=["No hay contratos activos"])
                self.contrato_combo.set("No hay contratos activos")
                self.limpiar_info_contrato()
                
        except Exception as e:
            print(f"Error cargando contratos: {e}")
            self.contrato_combo.configure(values=["Error cargando datos"])
            self.contrato_combo.set("Error cargando datos")
    
    def crear_info_contrato(self):
        """Mostrar información del contrato seleccionado"""
        self.frame_info = ctk.CTkFrame(self.frame_principal, corner_radius=10)
        self.frame_info.pack(pady=10, fill="x", padx=20)
        
        ctk.CTkLabel(self.frame_info, text="Información del Contrato", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Frame para las tarjetas de información
        frame_cards = ctk.CTkFrame(self.frame_info)
        frame_cards.pack(pady=10, padx=20, fill="x")
        
        # Configurar grid para las tarjetas
        frame_cards.grid_columnconfigure(0, weight=1)
        frame_cards.grid_columnconfigure(1, weight=1)
        frame_cards.grid_columnconfigure(2, weight=1)
        
        # Crear tarjetas de información
        self.info_labels = {}
        
        info_items = [
            ("💰 Monto Total", "monto_total", 0),
            ("📊 Cuota Mensual", "cuota_mensual", 1),
            ("✅ Cuotas Pagadas", "cuotas_pagadas", 0),
            ("⏳ Cuotas Restantes", "cuotas_restantes", 1),
            ("💵 Saldo Pendiente", "saldo_pendiente", 2)
        ]
        
        for item_text, key, col in info_items:
            frame_card = ctk.CTkFrame(frame_cards, corner_radius=8)
            frame_card.grid(row=0 if col < 2 else 1, column=col, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(frame_card, text=item_text, font=("Arial", 12)).pack(pady=(10, 0))
            label_valor = ctk.CTkLabel(frame_card, text="---", font=("Arial", 18, "bold"))
            label_valor.pack(pady=(5, 10))
            self.info_labels[key] = label_valor
    
    def limpiar_info_contrato(self):
        """Limpiar la información del contrato"""
        for key in self.info_labels:
            self.info_labels[key].configure(text="---")
        
        if hasattr(self, 'siguiente_cuota_label'):
            self.siguiente_cuota_label.configure(text="Cuota N°: ---")
    
    def cargar_info_contrato(self, event=None):
        """Cargar información del contrato seleccionado"""
        if not self.contrato_combo.get() or self.contrato_combo.get() in ["No hay contratos activos", "No hay contratos con saldo pendiente", "Error cargando datos"]:
            self.limpiar_info_contrato()
            return
        
        try:
            id_contrato = self.lista_contratos[self.contrato_combo.get()]
            self.id_contrato_actual = id_contrato
            
            conn = sqlite3.connect('database/prestamos.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Obtener información del contrato
            cursor.execute("""
                SELECT monto_total, cuota_mensual, numero_cuotas, monto
                FROM contratos
                WHERE id_contrato = ?
            """, (id_contrato,))
            
            contrato = cursor.fetchone()
            
            if contrato:
                self.cuota_mensual = contrato['cuota_mensual']
                self.monto_total = contrato['monto']
                
                # Obtener pagos realizados
                cursor.execute("""
                    SELECT COUNT(*) as pagadas, COALESCE(SUM(monto_pagado), 0) as total_pagado
                    FROM pagos
                    WHERE id_contrato = ?
                """, (id_contrato,))
                
                pagos = cursor.fetchone()
                pagadas = pagos['pagadas'] if pagos else 0
                total_pagado = pagos['total_pagado'] if pagos else 0
                
                cuotas_restantes = contrato['numero_cuotas'] - pagadas
                saldo_pendiente = contrato['monto'] - total_pagado
                
                # Actualizar labels
                self.info_labels["monto_total"].configure(text=f"${contrato['monto']:,.2f}")
                self.info_labels["cuota_mensual"].configure(text=f"${contrato['cuota_mensual']:,.2f}")
                self.info_labels["cuotas_pagadas"].configure(text=str(pagadas))
                self.info_labels["cuotas_restantes"].configure(text=str(cuotas_restantes))
                self.info_labels["saldo_pendiente"].configure(text=f"${saldo_pendiente:,.2f}")
                
                # Configurar siguiente número de cuota
                self.siguiente_cuota = pagadas + 1
                if hasattr(self, 'siguiente_cuota_label'):
                    self.siguiente_cuota_label.configure(text=f"Cuota N°: {self.siguiente_cuota}")
                
                # Habilitar/deshabilitar botón de pago
                if saldo_pendiente <= 0:
                    self.btn_registrar.configure(state="disabled", text="Contrato Pagado")
                else:
                    self.btn_registrar.configure(state="normal", text="Registrar Pago")
                
                # Cargar historial
                self.cargar_historial_pagos(id_contrato)
            
            conn.close()
            
        except Exception as e:
            print(f"Error cargando información: {e}")
            self.limpiar_info_contrato()
    
    def crear_registro_pago(self):
        """Crear formulario para registrar pago"""
        frame_pago = ctk.CTkFrame(self.frame_principal, corner_radius=10)
        frame_pago.pack(pady=20, fill="x", padx=20)
        
        ctk.CTkLabel(frame_pago, text="Registrar Nuevo Pago", font=("Arial", 18, "bold")).pack(pady=10)
        
        frame_campos = ctk.CTkFrame(frame_pago)
        frame_campos.pack(pady=10, padx=20, fill="x")
        
        # Siguiente cuota
        self.siguiente_cuota_label = ctk.CTkLabel(frame_campos, text="Cuota N°: ---", font=("Arial", 14, "bold"))
        self.siguiente_cuota_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        # Monto a pagar
        ctk.CTkLabel(frame_campos, text="Monto a Pagar:", font=("Arial", 13)).grid(row=0, column=1, padx=10, pady=10, sticky="e")
        self.monto_pago = ctk.CTkEntry(frame_campos, width=200, font=("Arial", 13), placeholder_text="0.00")
        self.monto_pago.grid(row=0, column=2, padx=10, pady=10, sticky="w")
        
        # Método de pago
        ctk.CTkLabel(frame_campos, text="Método de Pago:", font=("Arial", 13)).grid(row=0, column=3, padx=10, pady=10, sticky="e")
        self.metodo_pago = ctk.CTkComboBox(frame_campos, values=["efectivo", "transferencia", "tarjeta"], width=130)
        self.metodo_pago.set("efectivo")
        self.metodo_pago.grid(row=0, column=4, padx=10, pady=10, sticky="w")
        
        frame_botones = ctk.CTkFrame(frame_pago)
        frame_botones.pack(pady=15)
        
        # Botón registrar
        self.btn_registrar = ctk.CTkButton(frame_botones, text="Registrar Pago", command=self.registrar_pago, 
                                          fg_color="green", width=150, height=35, font=("Arial", 14))
        self.btn_registrar.pack(side="left", padx=10)
        
        # Botón para autocompletar cuota
        btn_autocompletar = ctk.CTkButton(frame_botones, text="Autocompletar Cuota", command=self.autocompletar_monto, 
                                         fg_color="blue", width=150, height=35, font=("Arial", 14))
        btn_autocompletar.pack(side="left", padx=10)
        
        # Botón para limpiar
        btn_limpiar = ctk.CTkButton(frame_botones, text="Limpiar", command=self.limpiar_campos_pago, 
                                   fg_color="orange", width=150, height=35, font=("Arial", 14))
        btn_limpiar.pack(side="left", padx=10)
    
    def autocompletar_monto(self):
        """Autocompletar el monto con el valor de la cuota mensual"""
        if hasattr(self, 'cuota_mensual') and self.cuota_mensual:
            self.monto_pago.delete(0, 'end')
            self.monto_pago.insert(0, f"{self.cuota_mensual:.2f}")
    
    def limpiar_campos_pago(self):
        """Limpiar campos de pago"""
        self.monto_pago.delete(0, 'end')
    
    def registrar_pago(self):
        """Registrar un nuevo pago"""
        if not hasattr(self, 'id_contrato_actual'):
            messagebox.showerror("Error", "Seleccione un contrato válido")
            return
        
        if not self.monto_pago.get():
            messagebox.showerror("Error", "Ingrese el monto a pagar")
            return
        
        try:
            monto = float(self.monto_pago.get())
            if monto <= 0:
                messagebox.showerror("Error", "El monto debe ser mayor a 0")
                return
            
            # Obtener saldo pendiente actual
            conn = sqlite3.connect('database/prestamos.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT c.monto, COALESCE(SUM(p.monto_pagado), 0) as total_pagado
                FROM contratos c
                LEFT JOIN pagos p ON c.id_contrato = p.id_contrato
                WHERE c.id_contrato = ?
                GROUP BY c.id_contrato
            """, (self.id_contrato_actual,))
            
            resultado = cursor.fetchone()
            saldo_pendiente = resultado['monto'] - resultado['total_pagado']
            
            if monto > saldo_pendiente:
                messagebox.showerror("Error", f"El monto excede el saldo pendiente (${saldo_pendiente:,.2f})")
                conn.close()
                return
            
            # Registrar pago
            cursor.execute("""
                INSERT INTO pagos (id_contrato, fecha_pago, monto_pagado, cuota_numero, metodo_pago)
                VALUES (?, ?, ?, ?, ?)
            """, (
                self.id_contrato_actual,
                datetime.now().strftime("%Y-%m-%d"),
                monto,
                self.siguiente_cuota,
                self.metodo_pago.get()
            ))
            
            # Verificar si el contrato está pagado
            nuevo_total_pagado = resultado['total_pagado'] + monto
            if nuevo_total_pagado >= resultado['monto']:
                cursor.execute("UPDATE contratos SET estado = 'pagado' WHERE id_contrato = ?", 
                              (self.id_contrato_actual,))
                messagebox.showinfo("Éxito", "¡Contrato pagado completamente!")
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", f"Pago de ${monto:,.2f} registrado correctamente")
            
            # Limpiar campos y recargar
            self.monto_pago.delete(0, 'end')
            self.cargar_contratos_combo()  # Recargar combobox
            self.cargar_info_contrato()  # Recargar información
            
        except ValueError:
            messagebox.showerror("Error", "Monto inválido")
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar el pago: {str(e)}")
    
    def crear_historial_pagos(self):
        """Crear tabla de historial de pagos"""
        frame_historial = ctk.CTkFrame(self.frame_principal, corner_radius=10)
        frame_historial.pack(pady=20, fill="both", expand=True, padx=20)
        
        ctk.CTkLabel(frame_historial, text="Historial de Pagos", font=("Arial", 18, "bold")).pack(pady=10)
        
        # Frame scrollable para la tabla
        self.frame_historial_tabla = ctk.CTkScrollableFrame(frame_historial)
        self.frame_historial_tabla.pack(fill="both", expand=True, pady=10, padx=10)
    
    def cargar_historial_pagos(self, id_contrato):
        """Cargar historial de pagos del contrato"""
        # Limpiar tabla anterior
        for widget in self.frame_historial_tabla.winfo_children():
            widget.destroy()
        
        try:
            conn = sqlite3.connect('database/prestamos.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT fecha_pago, cuota_numero, monto_pagado, metodo_pago, fecha_registro
                FROM pagos
                WHERE id_contrato = ?
                ORDER BY cuota_numero DESC
            """, (id_contrato,))
            
            pagos = cursor.fetchall()
            conn.close()
            
            if not pagos:
                ctk.CTkLabel(self.frame_historial_tabla, text="No hay pagos registrados para este contrato", 
                            font=("Arial", 14)).pack(pady=20)
                return
            
            # Encabezados
            headers = ["Fecha Pago", "Cuota N°", "Monto Pagado", "Método", "Fecha Registro"]
            for i, header in enumerate(headers):
                label = ctk.CTkLabel(self.frame_historial_tabla, text=header, font=("Arial", 13, "bold"))
                label.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            
            # Datos
            for row, pago in enumerate(pagos, start=1):
                ctk.CTkLabel(self.frame_historial_tabla, text=pago['fecha_pago'], font=("Arial", 12)).grid(row=row, column=0, padx=10, pady=2)
                ctk.CTkLabel(self.frame_historial_tabla, text=str(pago['cuota_numero']), font=("Arial", 12)).grid(row=row, column=1, padx=10, pady=2)
                ctk.CTkLabel(self.frame_historial_tabla, text=f"${pago['monto_pagado']:,.2f}", font=("Arial", 12)).grid(row=row, column=2, padx=10, pady=2)
                ctk.CTkLabel(self.frame_historial_tabla, text=pago['metodo_pago'], font=("Arial", 12)).grid(row=row, column=3, padx=10, pady=2)
                ctk.CTkLabel(self.frame_historial_tabla, text=pago['fecha_registro'], font=("Arial", 12)).grid(row=row, column=4, padx=10, pady=2)
            
            # Configurar columnas
            for i in range(len(headers)):
                self.frame_historial_tabla.grid_columnconfigure(i, weight=1)
                
        except Exception as e:
            print(f"Error cargando historial: {e}")
            ctk.CTkLabel(self.frame_historial_tabla, text=f"Error cargando historial: {str(e)}", 
                        font=("Arial", 14), text_color="red").pack(pady=20)