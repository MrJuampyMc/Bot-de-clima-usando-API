import tkinter as tk
from tkinter import ttk, messagebox
import requests
from datetime import datetime
import json
from PIL import Image, ImageTk
import io
import threading

class BotClima:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("🌤️ Bot del Clima - Tu Asistente Meteorológico")
        self.ventana.geometry("900x700")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg='#0b3b5c')
        
        # Configuración de la API
        # Regístrate en https://openweathermap.org/api para obtener tu API key gratis
        self.api_key = "3a4a5aff46a245c0cf67d00e2df89f34"  # Reemplaza con tu API key
        self.base_url = "http://api.openweathermap.org/data/2.5/"
        
        # Variables
        self.ciudad_actual = tk.StringVar(value="Santiago")
        self.unidades = tk.StringVar(value="metric")  # metric o imperial
        self.idioma = tk.StringVar(value="es")
        
        # Colores personalizados
        self.colores = {
            'fondo': '#0b3b5c',
            'card': '#1e5a7d',
            'texto': '#ffffff',
            'acento': '#ff9f43',
            'exito': '#10ac84',
            'peligro': '#ee5253',
            'info': '#0abde3'
        }
        
        self.crear_interfaz()
        self.obtener_clima()  # Cargar clima inicial
    
    def crear_interfaz(self):
        """Crear toda la interfaz del bot del clima"""
        
        # Frame principal
        marco_principal = tk.Frame(self.ventana, bg=self.colores['fondo'])
        marco_principal.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Título y encabezado
        frame_titulo = tk.Frame(marco_principal, bg=self.colores['fondo'])
        frame_titulo.pack(fill='x', pady=(0, 15))
        
        titulo = tk.Label(
            frame_titulo,
            text="🌤️ BOT DEL CLIMA",
            font=('Arial', 24, 'bold'),
            bg=self.colores['fondo'],
            fg=self.colores['acento']
        )
        titulo.pack()
        
        subtitulo = tk.Label(
            frame_titulo,
            text="Información meteorológica en tiempo real",
            font=('Arial', 10),
            bg=self.colores['fondo'],
            fg=self.colores['texto']
        )
        subtitulo.pack()
        
        # Panel de búsqueda
        frame_busqueda = tk.Frame(marco_principal, bg=self.colores['card'], relief=tk.RAISED, bd=0)
        frame_busqueda.pack(fill='x', pady=(0, 15), padx=10)
        
        tk.Label(
            frame_busqueda,
            text="📍 Ciudad:",
            font=('Arial', 12, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['texto']
        ).pack(side='left', padx=(15, 5), pady=15)
        
        self.entry_ciudad = tk.Entry(
            frame_busqueda,
            textvariable=self.ciudad_actual,
            font=('Arial', 12),
            bg='white',
            fg='black',
            width=25,
            relief=tk.FLAT
        )
        self.entry_ciudad.pack(side='left', padx=5, pady=15)
        self.entry_ciudad.bind('<Return>', lambda e: self.obtener_clima())
        
        # Selector de unidades
        tk.Label(
            frame_busqueda,
            text="🌡️ Unidades:",
            font=('Arial', 12, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['texto']
        ).pack(side='left', padx=(15, 5), pady=15)
        
        combo_unidades = ttk.Combobox(
            frame_busqueda,
            textvariable=self.unidades,
            values=['metric', 'imperial'],
            state='readonly',
            width=10,
            font=('Arial', 11)
        )
        combo_unidades.pack(side='left', padx=5, pady=15)
        combo_unidades.bind('<<ComboboxSelected>>', lambda e: self.obtener_clima())
        
        # Botón buscar
        btn_buscar = tk.Button(
            frame_busqueda,
            text="🔍 BUSCAR",
            font=('Arial', 11, 'bold'),
            bg=self.colores['info'],
            fg='white',
            activebackground=self.colores['acento'],
            relief=tk.RAISED,
            padx=20,
            pady=5,
            cursor='hand2',
            command=self.obtener_clima
        )
        btn_buscar.pack(side='right', padx=15, pady=15)
        
        # Contenedor principal de información
        frame_contenedor = tk.Frame(marco_principal, bg=self.colores['fondo'])
        frame_contenedor.pack(expand=True, fill='both')
        
        # Columna izquierda - Clima actual
        frame_actual = tk.Frame(frame_contenedor, bg=self.colores['card'], relief=tk.RAISED, bd=0)
        frame_actual.pack(side='left', expand=True, fill='both', padx=(0, 5))
        
        # Columna derecha - Pronóstico
        frame_pronostico = tk.Frame(frame_contenedor, bg=self.colores['card'], relief=tk.RAISED, bd=0)
        frame_pronostico.pack(side='right', expand=True, fill='both', padx=(5, 0))
        
        # === CLIMA ACTUAL ===
        self.crear_panel_actual(frame_actual)
        
        # === PRONÓSTICO ===
        self.crear_panel_pronostico(frame_pronostico)
        
        # Frame para información adicional
        frame_extra = tk.Frame(marco_principal, bg=self.colores['fondo'])
        frame_extra.pack(fill='x', pady=(10, 0))
        
        # Consejos del clima
        self.frame_consejos = tk.Frame(frame_extra, bg=self.colores['info'], relief=tk.RAISED, bd=0)
        self.frame_consejos.pack(fill='x', pady=5)
        
        self.label_consejo = tk.Label(
            self.frame_consejos,
            text="💡 Consejo: Usa ropa adecuada según el clima",
            font=('Arial', 10, 'italic'),
            bg=self.colores['info'],
            fg='white',
            pady=8
        )
        self.label_consejo.pack()
    
    def crear_panel_actual(self, parent):
        """Crear panel del clima actual"""
        
        # Título
        tk.Label(
            parent,
            text="🌍 CLIMA ACTUAL",
            font=('Arial', 14, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['acento'],
            pady=10
        ).pack()
        
        # Frame para ícono y temperatura
        frame_icono_temp = tk.Frame(parent, bg=self.colores['card'])
        frame_icono_temp.pack(pady=10)
        
        self.label_icono = tk.Label(
            frame_icono_temp,
            text="🌡️",
            font=('Arial', 60),
            bg=self.colores['card'],
            fg=self.colores['texto']
        )
        self.label_icono.pack()
        
        self.label_temperatura = tk.Label(
            frame_icono_temp,
            text="--°C",
            font=('Arial', 42, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['texto']
        )
        self.label_temperatura.pack()
        
        self.label_descripcion = tk.Label(
            parent,
            text="Cargando...",
            font=('Arial', 16),
            bg=self.colores['card'],
            fg=self.colores['info']
        )
        self.label_descripcion.pack(pady=5)
        
        self.label_ciudad = tk.Label(
            parent,
            text="Ciudad",
            font=('Arial', 18, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['acento']
        )
        self.label_ciudad.pack(pady=5)
        
        # Separador
        tk.Frame(parent, height=2, bg=self.colores['fondo']).pack(fill='x', padx=20, pady=15)
        
        # Información detallada
        frame_detalles = tk.Frame(parent, bg=self.colores['card'])
        frame_detalles.pack(fill='x', padx=20, pady=10)
        
        # Sensación térmica
        self.crear_item_detalle(frame_detalles, "🌡️ Sensación térmica:", "--", 0)
        # Humedad
        self.crear_item_detalle(frame_detalles, "💧 Humedad:", "--%", 1)
        # Viento
        self.crear_item_detalle(frame_detalles, "💨 Viento:", "-- km/h", 2)
        # Presión
        self.crear_item_detalle(frame_detalles, "📊 Presión:", "-- hPa", 3)
        # Visibilidad
        self.crear_item_detalle(frame_detalles, "👁️ Visibilidad:", "-- km", 4)
        # Nubes
        self.crear_item_detalle(frame_detalles, "☁️ Nubes:", "--%", 5)
    
    def crear_item_detalle(self, parent, label, valor, row):
        """Crear un item de detalle"""
        frame = tk.Frame(parent, bg=self.colores['card'])
        frame.grid(row=row, column=0, sticky='ew', pady=5)
        
        tk.Label(
            frame,
            text=label,
            font=('Arial', 11),
            bg=self.colores['card'],
            fg=self.colores['texto']
        ).pack(side='left')
        
        if label == "🌡️ Sensación térmica:":
            self.label_sensacion = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_sensacion.pack(side='right')
        elif label == "💧 Humedad:":
            self.label_humedad = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_humedad.pack(side='right')
        elif label == "💨 Viento:":
            self.label_viento = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_viento.pack(side='right')
        elif label == "📊 Presión:":
            self.label_presion = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_presion.pack(side='right')
        elif label == "👁️ Visibilidad:":
            self.label_visibilidad = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_visibilidad.pack(side='right')
        elif label == "☁️ Nubes:":
            self.label_nubes = tk.Label(
                frame,
                text=valor,
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            self.label_nubes.pack(side='right')
    
    def crear_panel_pronostico(self, parent):
        """Crear panel del pronóstico extendido"""
        
        tk.Label(
            parent,
            text="📅 PRONÓSTICO 5 DÍAS",
            font=('Arial', 14, 'bold'),
            bg=self.colores['card'],
            fg=self.colores['acento'],
            pady=10
        ).pack()
        
        # Frame para los días del pronóstico
        self.frame_dias = tk.Frame(parent, bg=self.colores['card'])
        self.frame_dias.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Inicializar labels del pronóstico
        self.dias_labels = []
        for i in range(5):
            frame_dia = tk.Frame(self.frame_dias, bg=self.colores['card'], relief=tk.RAISED, bd=1)
            frame_dia.pack(fill='x', pady=5)
            
            dia_label = tk.Label(
                frame_dia,
                text=f"Día {i+1}",
                font=('Arial', 11, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            dia_label.pack(pady=5)
            
            temp_label = tk.Label(
                frame_dia,
                text="--°C",
                font=('Arial', 14, 'bold'),
                bg=self.colores['card'],
                fg=self.colores['info']
            )
            temp_label.pack()
            
            desc_label = tk.Label(
                frame_dia,
                text="---",
                font=('Arial', 9),
                bg=self.colores['card'],
                fg=self.colores['texto']
            )
            desc_label.pack(pady=5)
            
            self.dias_labels.append({
                'frame': frame_dia,
                'dia': dia_label,
                'temp': temp_label,
                'desc': desc_label
            })
    
    def obtener_clima(self):
        """Obtener datos del clima desde la API"""
        
        def fetch():
            try:
                ciudad = self.ciudad_actual.get()
                unidades = self.unidades.get()
                
                # Parámetros de la API
                params = {
                    'q': ciudad,
                    'appid': self.api_key,
                    'units': unidades,
                    'lang': 'es'
                }
                
                # Obtener clima actual
                url_actual = f"{self.base_url}weather"
                respuesta_actual = requests.get(url_actual, params=params, timeout=10)
                
                if respuesta_actual.status_code == 200:
                    datos_actual = respuesta_actual.json()
                    self.actualizar_clima_actual(datos_actual)
                    
                    # Obtener pronóstico
                    url_pronostico = f"{self.base_url}forecast"
                    respuesta_pronostico = requests.get(url_pronostico, params=params, timeout=10)
                    
                    if respuesta_pronostico.status_code == 200:
                        datos_pronostico = respuesta_pronostico.json()
                        self.actualizar_pronostico(datos_pronostico)
                    
                    # Actualizar consejo
                    self.actualizar_consejo(datos_actual)
                else:
                    self.ventana.after(0, lambda: messagebox.showerror(
                        "Error", 
                        f"No se encontró la ciudad '{ciudad}'\nVerifica el nombre e intenta nuevamente"
                    ))
                    
            except requests.exceptions.Timeout:
                self.ventana.after(0, lambda: messagebox.showerror("Error", "Tiempo de espera agotado"))
            except requests.exceptions.ConnectionError:
                self.ventana.after(0, lambda: messagebox.showerror("Error", "Error de conexión a internet"))
            except Exception as e:
                self.ventana.after(0, lambda: messagebox.showerror("Error", f"Error inesperado: {str(e)}"))
        
        # Ejecutar en hilo separado
        threading.Thread(target=fetch, daemon=True).start()
    
    def actualizar_clima_actual(self, datos):
        """Actualizar la interfaz con el clima actual"""
        
        def update():
            # Temperatura
            temp = datos['main']['temp']
            temp_sensacion = datos['main']['feels_like']
            unidad = "°C" if self.unidades.get() == "metric" else "°F"
            
            self.label_temperatura.config(text=f"{temp:.1f}{unidad}")
            self.label_sensacion.config(text=f"{temp_sensacion:.1f}{unidad}")
            
            # Descripción y ciudad
            descripcion = datos['weather'][0]['description'].capitalize()
            self.label_descripcion.config(text=descripcion)
            self.label_ciudad.config(text=f"{datos['name']}, {datos['sys']['country']}")
            
            # Icono según el clima
            icono_id = datos['weather'][0]['id']
            self.label_icono.config(text=self.obtener_icono(icono_id))
            
            # Humedad
            humedad = datos['main']['humidity']
            self.label_humedad.config(text=f"{humedad}%")
            
            # Viento
            velocidad_viento = datos['wind']['speed']
            unidad_viento = "km/h" if self.unidades.get() == "metric" else "mph"
            self.label_viento.config(text=f"{velocidad_viento:.1f} {unidad_viento}")
            
            # Presión
            presion = datos['main']['pressure']
            self.label_presion.config(text=f"{presion} hPa")
            
            # Visibilidad
            visibilidad = datos.get('visibility', 0) / 1000
            self.label_visibilidad.config(text=f"{visibilidad:.1f} km")
            
            # Nubes
            nubes = datos['clouds']['all']
            self.label_nubes.config(text=f"{nubes}%")
        
        self.ventana.after(0, update)
    
    def actualizar_pronostico(self, datos):
        """Actualizar el pronóstico de 5 días"""
        
        # Procesar datos del pronóstico (tomar un dato por día)
        pronostico_diario = {}
        
        for item in datos['list']:
            fecha = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
            if fecha not in pronostico_diario:
                pronostico_diario[fecha] = {
                    'temp': item['main']['temp'],
                    'desc': item['weather'][0]['description'].capitalize(),
                    'icono': item['weather'][0]['id']
                }
        
        # Tomar los primeros 5 días
        dias = list(pronostico_diario.items())[:5]
        
        def update():
            for i, (fecha, datos_dia) in enumerate(dias):
                if i < len(self.dias_labels):
                    # Formatear fecha
                    fecha_obj = datetime.strptime(fecha, '%Y-%m-%d')
                    nombre_dia = fecha_obj.strftime('%A').capitalize()
                    
                    self.dias_labels[i]['dia'].config(text=nombre_dia)
                    
                    unidad = "°C" if self.unidades.get() == "metric" else "°F"
                    temp = datos_dia['temp']
                    self.dias_labels[i]['temp'].config(text=f"{temp:.1f}{unidad}")
                    
                    desc = datos_dia['desc']
                    if len(desc) > 15:
                        desc = desc[:12] + "..."
                    self.dias_labels[i]['desc'].config(text=desc)
        
        self.ventana.after(0, update)
    
    def actualizar_consejo(self, datos):
        """Actualizar consejo según el clima"""
        
        temp = datos['main']['temp']
        humedad = datos['main']['humidity']
        viento = datos['wind']['speed']
        descripcion = datos['weather'][0]['description'].lower()
        
        if self.unidades.get() == "metric":
            # Consejos para clima cálido
            if temp > 30:
                consejo = "☀️ Hace mucho calor! Mantente hidratado y usa protector solar"
            elif temp > 25:
                consejo = "🌤️ Clima agradable, ideal para actividades al aire libre"
            elif temp < 10:
                consejo = "❄️ Hace frío! Abrígate bien para salir"
            elif temp < 0:
                consejo = "🥶 Temperaturas bajo cero! Extremo cuidado al salir"
            else:
                consejo = "🌡️ Temperatura agradable, disfruta el día"
            
            # Consejos adicionales
            if "lluv" in descripcion:
                consejo = "☔ Está lloviendo! No olvides tu paraguas"
            elif "nieve" in descripcion:
                consejo = "❄️ Está nevando! Conduce con precaución"
            elif viento > 30:
                consejo = "💨 Viento fuerte! Asegura objetos que puedan volar"
            elif humedad > 80:
                consejo = "💧 Alta humedad! Sensación de bochorno"
        else:
            # Unidades imperiales
            if temp > 86:
                consejo = "☀️ Hace mucho calor! Mantente hidratado y usa protector solar"
            elif temp > 77:
                consejo = "🌤️ Clima agradable, ideal para actividades al aire libre"
            elif temp < 50:
                consejo = "❄️ Hace frío! Abrígate bien para salir"
            else:
                consejo = "🌡️ Temperatura agradable, disfruta el día"
        
        self.ventana.after(0, lambda: self.label_consejo.config(text=f"💡 {consejo}"))
    
    def obtener_icono(self, icono_id):
        """Obtener emoji según el código del clima"""
        if icono_id >= 200 and icono_id < 300:
            return "⛈️"  # Tormenta
        elif icono_id >= 300 and icono_id < 400:
            return "🌧️"  # Lluvia ligera
        elif icono_id >= 500 and icono_id < 600:
            return "🌧️"  # Lluvia
        elif icono_id >= 600 and icono_id < 700:
            return "❄️"  # Nieve
        elif icono_id >= 700 and icono_id < 800:
            return "🌫️"  # Niebla
        elif icono_id == 800:
            return "☀️"  # Despejado
        elif icono_id > 800:
            return "☁️"  # Nublado
        else:
            return "🌡️"

# Versión demo sin API key (usando datos simulados)
class BotClima(BotClima):
    def __init__(self, ventana):
        self.api_key = "3a4a5aff46a245c0cf67d00e2df89f34"
        super().__init__(ventana)
    
    def obtener_clima(self):
        """Versión demo con datos simulados"""
        # Simular datos del clima
        datos_simulados = {
            'name': self.ciudad_actual.get(),
            'sys': {'country': 'Demo'},
            'main': {
                'temp': 22.5,
                'feels_like': 21.8,
                'humidity': 65,
                'pressure': 1013
            },
            'weather': [{'id': 800, 'description': 'cielo despejado'}],
            'wind': {'speed': 12.5},
            'visibility': 10000,
            'clouds': {'all': 10}
        }
        self.actualizar_clima_actual(datos_simulados)
        self.actualizar_consejo(datos_simulados)
        
        # Pronóstico simulado
        self.actualizar_pronostico_demo()
    
    def actualizar_pronostico_demo(self):
        """Pronóstico simulado para demo"""
        dias_simulados = [
            {'temp': 23.5, 'desc': 'Soleado'},
            {'temp': 21.0, 'desc': 'Parcial nublado'},
            {'temp': 19.5, 'desc': 'Lluvia ligera'},
            {'temp': 20.0, 'desc': 'Nublado'},
            {'temp': 22.0, 'desc': 'Despejado'}
        ]
        
        for i, datos_dia in enumerate(dias_simulados):
            if i < len(self.dias_labels):
                unidad = "°C" if self.unidades.get() == "metric" else "°F"
                self.dias_labels[i]['dia'].config(text=f"Día {i+1}")
                self.dias_labels[i]['temp'].config(text=f"{datos_dia['temp']}{unidad}")
                self.dias_labels[i]['desc'].config(text=datos_dia['desc'])

# Ejecutar aplicación
if __name__ == "__main__":
    ventana = tk.Tk()
    # Usa BotClima si tienes API key, o BotClimaDemo para probar sin API
    app = BotClima(ventana)  # Versión demo
    # app = BotClima(ventana)  # Versión con API real
    ventana.mainloop()