import datetime
from abc import ABC, abstractmethod

# --- 1. EXCEPCIONES PERSONALIZADAS ---
class SoftwareFJError(Exception):
    """Clase base para excepciones del sistema."""
    pass

class ValidacionError(SoftwareFJError):
    """Se lanza cuando los datos de entrada son incorrectos."""
    pass

class ReservaInvalidaError(SoftwareFJError):
    """Se lanza ante errores en la lógica de reserva."""
    pass

# --- 2. LOGS (REGISTRO DE EVENTOS) ---
def registrar_log(mensaje):
    """Registra errores y eventos en un archivo físico."""
    try:
        with open("log_sistema.txt", "a", encoding="utf-8") as f:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {mensaje}\n")
    except IOError:
        print("Error crítico: No se pudo escribir en el archivo de logs.")

# --- 3. CLASES ABSTRACTAS Y ENTIDADES ---
class EntidadBase(ABC):
    """Clase abstracta para entidades generales."""
    def __init__(self, id_entidad):
        self.id_entidad = id_entidad

    @abstractmethod
    def mostrar_detalle(self):
        pass

class Cliente(EntidadBase):
    """Implementa encapsulación rigurosa."""
    def __init__(self, id_cliente, nombre, email):
        super().__init__(id_cliente)
        self.__nombre = None
        self.__email = None
        # Validaciones automáticas al instanciar
        self.nombre = nombre
        self.email = email

    @property
    def nombre(self): return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or len(valor) < 3:
            raise ValidacionError("Nombre inválido: debe tener al menos 3 caracteres.")
        self.__nombre = valor

    @property
    def email(self): return self.__email

    @email.setter
    def email(self, valor):
        if "@" not in valor:
            raise ValidacionError(f"Email '{valor}' no tiene formato correcto.")
        self.__email = valor

    def mostrar_detalle(self):
        return f"Cliente: {self.nombre} | ID: {self.id_entidad}"

# --- 4. JERARQUÍA DE SERVICIOS (POLIMORFISMO) ---
class Servicio(ABC):
    """Clase abstracta Servicio."""
    def __init__(self, nombre_servicio, costo_hora):
        self.nombre_servicio = nombre_servicio
        self.costo_hora = costo_hora

    @abstractmethod
    def calcular_costo(self, horas, **kwargs):
        """Método polimórfico."""
        pass

class ReservaSala(Servicio):
    def calcular_costo(self, horas, personas=1):
        return (self.costo_hora * horas) + (personas * 5000)

class AlquilerEquipo(Servicio):
    def calcular_costo(self, horas, seguro=True):
        costo = self.costo_hora * horas
        if seguro: costo += 12000
        return costo

class AsesoriaEspecializada(Servicio):
    def calcular_costo(self, horas, descuento=0):
        total = self.costo_hora * horas
        return total * (1 - (descuento / 100))

# --- 5. GESTIÓN DE RESERVAS ---
class Reserva:
    """Clase integradora con manejo avanzado de excepciones."""
    def __init__(self, cliente, servicio, duracion, **opciones):
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.opciones = opciones

    def procesar(self):
        try:
            if self.duracion <= 0:
                raise ValueError("La duración no puede ser negativa o cero.")
            
            total = self.servicio.calcular_costo(self.duracion, **self.opciones)
            print(f"Reserva exitosa: {self.servicio.nombre_servicio} - Total: ${total}")
            registrar_log(f"EXITO: Reserva para {self.cliente.nombre}")

        except ValueError as e:
            error_msg = f"Parámetro inválido: {e}"
            registrar_log(f"ERROR: {error_msg}")
            raise ReservaInvalidaError(error_msg) from e
        
        except Exception as e:
            registrar_log(f"ERROR INESPERADO: {e}")
            print(f"Error en proceso: {e}")
            
        else:
            print("Operación completada sin errores.")
        finally:
            print(f"--- Fin de gestión para ID: {self.cliente.id_entidad} ---")

# --- 6. SIMULACIÓN DE 10 OPERACIONES ---
def simular_sistema():
    print(">>> INICIANDO SISTEMA SOFTWARE FJ <<<\n")
    
    sala = ReservaSala("Sala Creativa", 15000)
    equipo = AlquilerEquipo("PC Gamer", 20000)
    asesoria = AsesoriaEspecializada("Consultoría IT", 40000)

    casos = [
        ("C01", "Alvaro", "alvaro@ing.com", sala, 2, {"personas": 4}),
        ("C02", "Juan", "juan@mail.com", equipo, 1, {"seguro": True}),
        ("C03", "Ma", "error@mail.com", asesoria, 1, {}),          # Falla: Nombre corto
        ("C04", "Maria", "sin_correo", sala, 3, {}),                # Falla: Email inválido
        ("C05", "Pedro", "pedro@mail.com", sala, -1, {}),          # Falla: Duración negativa
        ("C06", "Lucia", "lucia@web.com", asesoria, 4, {"descuento": 15}),
        ("C07", "Carlos", "carlos@mail.com", equipo, 5, {"seguro": False}),
        ("C08", "Ana", "ana@mail.com", sala, 2, {"personas": 10}),
        ("C09", "Luis", "luis@mail.com", equipo, 0, {}),            # Falla: Duración cero
        ("C10", "Elena", "elena@mail.com", asesoria, 3, {}),
    ]

    for i, datos in enumerate(casos, 1):
        print(f"\nOPERACIÓN #{i}")
        try:
            c = Cliente(datos[0], datos[1], datos[2])
            res = Reserva(c, datos[3], datos[4], **datos[5])
            res.procesar()
        except ValidacionError as ve:
            print(f"ERROR DE VALIDACIÓN: {ve}")
            registrar_log(f"FALLA OPERACIÓN #{i}: {ve}")
        except Exception as general:
            print(f"FALLA CRÍTICA: {general}")

if __name__ == "__main__":
    simular_sistema()