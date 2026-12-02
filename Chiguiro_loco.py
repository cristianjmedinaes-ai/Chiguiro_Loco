"""
CHIGUIRE LOCO - Golpea los chiguires con el mouse antes de que se escondan.
  Chiguire +10 | Chiguire dorado +50 | Reloj +3 s | Bomba (fotos de "Imagenes"): -1 vida
  Cada 5 aciertos seguidos sube el combo. Espacio: jugar otra vez.

4 PILARES DE LA POO
  Abstraccion     -> Objetivo es abstracta: obliga a definir dibujar() y al_golpear().
  Encapsulamiento -> atributos privados (__puntos, __vidas, __duracion...) que solo
                     cambian con metodos que validan.
  Herencia        -> Chiguire, Bomba y Reloj heredan de Objetivo; ChiguireDorado
                     hereda de Chiguire; ChiguireLoco hereda de tk.Tk.
  Polimorfismo    -> el juego llama al_golpear(), al_escapar() y dibujar() sin saber
                     que objetivo es, y cada clase responde distinto.
"""
import random
import tkinter as tk
from abc import ABC, abstractmethod
from pathlib import Path

CELDA, N, TAM_CARA = 160, 3, 76


def cargar_cara(ruta):
    """Recorta la foto en un circulo de TAM_CARA pixeles para ponerla en la bomba."""
    foto, cara = tk.PhotoImage(file=ruta), tk.PhotoImage()
    lado = min(foto.width(), foto.height())
    x0, y0, paso = (foto.width() - lado) // 2, (foto.height() - lado) // 2, max(1, round(lado / TAM_CARA))
    cara.tk.call(cara, "copy", foto, "-from", x0, y0, x0 + lado, y0 + lado, "-subsample", paso, paso)
    r = cara.width() / 2
    for x in range(cara.width()):
        for y in range(cara.height()):
            if (x + .5 - r) ** 2 + (y + .5 - r) ** 2 > r * r:
                cara.transparency_set(x, y, True)
    return cara


class Objetivo(ABC):                          # ABSTRACCION
    DURACION, COLOR_TEXTO = 14, "#fff3b0"     # DURACION: decimas de segundo afuera del hoyo

    def __init__(self, celda):
        self.__celda, self.__duracion = celda, self.DURACION    # ENCAPSULAMIENTO

    @property
    def celda(self):
        return self.__celda

    def tick(self):
        """Resta tiempo y dice si sigue afuera del hoyo."""
        self.__duracion -= 1
        return self.__duracion > 0

    def al_escapar(self, juego):              # por defecto no pasa nada
        pass

    @abstractmethod
    def dibujar(self, c, x, y): ...

    @abstractmethod
    def al_golpear(self, juego): ...


class Chiguire(Objetivo):                     # HERENCIA
    PUNTOS, PIEL, OSCURO, HOCICO = 10, "#a47148", "#6d4524", "#7e5434"

    def dibujar(self, c, x, y):
        c.create_polygon(x - 30, y - 70, x + 30, y - 70, x + 38, y + 26, x - 38, y + 26, smooth=True, fill=self.PIEL, outline=self.OSCURO, width=2)  # cabeza
        for dx in (-25, 25):
            c.create_oval(x + dx - 8, y - 78, x + dx + 8, y - 64, fill=self.OSCURO, outline="")   # orejas
            c.create_oval(x + dx * .76 - 4, y - 46, x + dx * .76 + 4, y - 37, fill="black")      # ojos
        c.create_polygon(x - 30, y - 12, x + 30, y - 12, x + 34, y + 26, x - 34, y + 26, smooth=True, fill=self.HOCICO, outline="")    # hocico
        c.create_polygon(x - 20, y - 8, x + 20, y - 8, x + 16, y + 4, x - 16, y + 4, smooth=True, fill="#3e2723", outline="")     # nariz
        c.create_line(x, y + 4, x, y + 12, x - 9, y + 16, x, y + 12, x + 9, y + 16,  fill="#3e2723", width=2)   # boca

    def al_golpear(self, juego):
        return juego.sumar_puntos(self.PUNTOS)

    def al_escapar(self, juego):              # POLIMORFISMO: si se escapa, pierdes el combo
        juego.romper_combo()


class ChiguireDorado(Chiguire):               # Objetivo -> Chiguire -> ChiguireDorado
    PUNTOS, DURACION, PIEL, OSCURO, HOCICO = 50, 8, "#f4c542", "#b8860b", "#dcaa2a"

    def dibujar(self, c, x, y):
        super().dibujar(c, x, y)
        c.create_text(x, y - 92, text="★", fill="#fff3b0", font=("Segoe UI", 20))


class Bomba(Objetivo):
    DURACION, COLOR_TEXTO, CARAS = 18, "#ff5c5c", []       # CARAS se llena al abrir el juego

    def __init__(self, celda):
        super().__init__(celda)
        self.__cara = random.choice(self.CARAS) if self.CARAS else None

    def dibujar(self, c, x, y):
        c.create_oval(x - 44, y - 56, x + 44, y + 32, fill="#222", outline="#666", width=2)
        if self.__cara:
            c.create_image(x, y - 12, image=self.__cara)
        c.create_line(x + 30, y - 46, x + 42, y - 70, fill="#c8a165", width=4)                   # mecha
        c.create_oval(x + 36, y - 80, x + 50, y - 66, fill="#ff9a3c", outline="#ffd23f")

    def al_golpear(self, juego):
        juego.perder_vida()
        return "¡BOOM! -1 vida"


class Reloj(Objetivo):
    DURACION = 10

    def dibujar(self, c, x, y):
        c.create_oval(x - 32, y - 46, x + 32, y + 18, fill="white", outline="#4f8cff", width=4)
        c.create_line(x, y - 36, x, y - 14, x + 16, y - 14, width=3)

    def al_golpear(self, juego):
        juego.sumar_tiempo(3)
        return "+3 segundos"


class ChiguireLoco(tk.Tk):
    TIPOS, PESOS = (Chiguire, ChiguireDorado, Bomba, Reloj), (68, 10, 17, 5)

    def __init__(self):
        super().__init__()
        self.title("Chigüire Loco")
        self.resizable(False, False)
        Bomba.CARAS = [cargar_cara(r) for r in sorted(Path(__file__).with_name("Imagenes").glob("*.png"))]
        self.info = tk.Label(self, font=("Segoe UI", 15, "bold"), bg="#2d5016", fg="white", pady=8)
        self.info.pack(fill="x")
        self.canvas = tk.Canvas(self, width=N * CELDA, height=N * CELDA, bg="#4a7c2a", highlightthickness=0, cursor="hand2")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.clic)
        self.bind("<space>", lambda e: self.__jugando or self.nueva_partida())
        self.__record = 0
        self.nueva_partida()
        self.ciclo()

    def nueva_partida(self):
        self.__puntos, self.__vidas, self.__tiempo, self.__transcurrido = 0, 3, 30.0, 0.0
        self.__combo, self.__jugando, self.objetivos, self.textos = 0, True, [], []

    # ---- ENCAPSULAMIENTO: el estado solo cambia con estos metodos ----
    def sumar_puntos(self, base):
        if base < 0:
            raise ValueError("Los puntos no pueden ser negativos.")
        self.__combo += 1
        multi = 1 + self.__combo // 5
        self.__puntos += base * multi
        return f"+{base * multi}" + (f" x{multi}" if multi > 1 else "")

    def romper_combo(self):
        self.__combo = 0

    def perder_vida(self):
        self.__vidas = max(0, self.__vidas - 1)
        self.romper_combo()

    def sumar_tiempo(self, segundos):
        if segundos < 0:
            raise ValueError("El tiempo extra no puede ser negativo.")
        self.__tiempo += segundos

    def ciclo(self):                          # cada 0,1 segundos
        if self.__jugando:
            self.__tiempo -= .1
            self.__transcurrido += .1
            for o in self.objetivos[:]:
                if not o.tick():
                    o.al_escapar(self)        # POLIMORFISMO
                    self.objetivos.remove(o)
            ocupadas = {o.celda for o in self.objetivos}
            libres = [(f, c) for f in range(N) for c in range(N) if (f, c) not in ocupadas]
            if libres and random.random() < min(.1 + self.__transcurrido * .01, .4):
                self.objetivos.append(random.choices(self.TIPOS, self.PESOS)[0](random.choice(libres)))
            if self.__tiempo <= 0 or self.__vidas <= 0:
                self.__jugando = False
                self.__record = max(self.__record, self.__puntos)
        self.dibujar()
        self.after(100, self.ciclo)

    def clic(self, evento):
        if not self.__jugando:
            return
        for o in self.objetivos:
            if o.celda == (evento.y // CELDA, evento.x // CELDA):
                self.objetivos.remove(o)
                self.textos.append([evento.x, evento.y - 30, o.al_golpear(self), o.COLOR_TEXTO, 10])  # POLIMORFISMO
                return
        self.romper_combo()                   # golpe al aire

    def dibujar(self):
        c = self.canvas
        c.delete("all")
        en_celda = {o.celda: o for o in self.objetivos}
        for f in range(N):
            for col in range(N):
                x, y = col * CELDA + CELDA // 2, f * CELDA + CELDA // 2 + 15
                c.create_oval(x - 55, y - 2, x + 55, y + 32, fill="#2b1a0e", outline="#3d2a17", width=3)
                if (f, col) in en_celda:
                    en_celda[(f, col)].dibujar(c, x, y)    # POLIMORFISMO
        for t in self.textos:
            c.create_text(t[0], t[1], text=t[2], fill=t[3], font=("Segoe UI", 20, "bold"))
            t[1], t[4] = t[1] - 3, t[4] - 1
        self.textos = [t for t in self.textos if t[4] > 0]
        self.info.config(text=f"⏱ {max(0, self.__tiempo):.0f}s     {'❤' * self.__vidas}{'♡' * (3 - self.__vidas)}" f"     Puntos: {self.__puntos}     Combo: {self.__combo}")
        if not self.__jugando:
            c.create_rectangle(40, 150, N * CELDA - 40, N * CELDA - 150, fill="#1b1b1b", outline="#f4c542", width=3)
            c.create_text(N * CELDA // 2, 200, text="¡FIN DEL JUEGO!", fill="#f4c542", font=("Segoe UI", 24, "bold"))
            c.create_text(N * CELDA // 2, 255, fill="white", font=("Segoe UI", 13), justify="center", text=f"Puntos: {self.__puntos}   Récord: {self.__record}\n\nEspacio para jugar otra vez")

if __name__ == "__main__":
    ChiguireLoco().mainloop()
