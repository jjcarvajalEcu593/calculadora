from kivy.uix.widget import Widget
from kivymd.app import MDApp
from kivymd.icon_definitions import md_icons
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton, MDIconButton, MDRaisedButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.textfield import MDTextField

from pathlib import Path
from kivy.utils import platform

from calculadora import Historial, evaluar_expresion


class CalculadoraApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = None
        self.dialogo_historial = None

    def on_start(self):
        ruta_db = (
            Path(self.user_data_dir) / "historial_calculadora.db"
            if platform == "android"
            else Path("historial_calculadora.db")
        )
        self.db = Historial(ruta_db)

    def _asegurar_db(self):
        if self.db is None:
            ruta_db = (
                Path(self.user_data_dir) / "historial_calculadora.db"
                if platform == "android"
                else Path("historial_calculadora.db")
            )
            self.db = Historial(ruta_db)
            
    def build(self):
        self.title = "Calculadora KivyMD"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"

        root = MDBoxLayout(orientation="vertical", padding=16, spacing=12)

        # Barra superior: historial a la izquierda y selector de colores a la derecha
        barra_superior = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height="48dp",
            spacing=4,
        )
        btn_historial = MDIconButton(
            icon="history",
            on_release=self.mostrar_historial,
        )
        barra_superior.add_widget(btn_historial)
        barra_superior.add_widget(Widget())  # Empuja los círculos de color a la derecha

        # Paletas de KivyMD 1.2.0 con su color RGB para pintar cada círculo
        colores = [
            ("Blue", (0.13, 0.59, 0.95, 1)),       # Azul
            ("DeepPurple", (0.40, 0.23, 0.72, 1)), # Morado
            ("Red", (0.96, 0.26, 0.21, 1)),        # Rojo
            ("Amber", (1.0, 0.76, 0.03, 1)),       # Amarillo
            ("Green", (0.30, 0.69, 0.31, 1)),      # Verde
        ]

        for paleta, rgba in colores:
            btn_color = MDIconButton(
                icon="circle",
                font_size="22sp",
                theme_icon_color="Custom",
                icon_color=rgba,
                on_release=lambda btn, p=paleta: self.cambiar_tema(p),
            )
            barra_superior.add_widget(btn_color)

        root.add_widget(barra_superior)

        # Pantalla principal
        self.pantalla = MDTextField(
            hint_text="0",
            halign="right",
            font_size="32sp",
            readonly=True,
        )
        root.add_widget(self.pantalla)

        # Grilla de 4 columnas x 5 filas
        grilla = MDGridLayout(cols=4, spacing=10)
        botones = [
            "(", ")", "C", "/",
            "7", "8", "9", "×",
            "4", "5", "6", "-",
            "1", "2", "3", "+",
            "0", ".", "DEL", "=",
        ]

        for texto in botones:
            if texto == "DEL":
                btn = MDRaisedButton(
                    text=md_icons["backspace-outline"],
                    font_name="Icons",
                    font_size="24sp",
                    size_hint=(1, 1),
                )
                btn.bind(on_release=self.borrar_ultimo)
            else:
                btn = MDRaisedButton(
                    text=texto,
                    size_hint=(1, 1),
                    font_size="22sp",
                )
                btn.bind(on_release=self.al_presionar)
            grilla.add_widget(btn)

        root.add_widget(grilla)
        return root

    def cambiar_tema(self, paleta: str):
        self.theme_cls.primary_palette = paleta

    def borrar_ultimo(self, *args):
        actual = self.pantalla.text
        self.pantalla.text = "" if actual == "Error" else actual[:-1]

    def al_presionar(self, boton):
        texto = boton.text
        actual = self.pantalla.text

        if texto == "C":
            self.pantalla.text = ""
        elif texto == "=":
            if actual:
                expresion_python = actual.replace("×", "*")
                resultado = evaluar_expresion(expresion_python)
                self.pantalla.text = resultado
                if resultado != "Error" and resultado != actual:
                    self.db.guardar_operacion(actual, resultado)
        else:
            if actual == "Error":
                actual = ""

            if texto in "+-×/":
                if texto == "-" and (not actual or actual[-1] == "("):
                    self.pantalla.text = actual + texto
                    return
                if not actual or actual[-1] in "+-×/(.":
                    return

            elif texto == ".":
                ultimo_numero = actual
                for sep in "+-×/()":
                    ultimo_numero = ultimo_numero.split(sep)[-1]
                if "." in ultimo_numero:
                    return
                if not ultimo_numero:
                    texto = "0."

            elif texto == ")":
                if actual.count("(") <= actual.count(")") or actual[-1] in "+-×/(.":
                    return

            elif texto == "(" and actual and (actual[-1].isdigit() or actual[-1] == ")"):
                texto = "×("

            self.pantalla.text = actual + texto

    def mostrar_historial(self, *args):
        registros = self.db.obtener_ultimas(10)
        if not registros:
            texto_historial = "Aún no hay operaciones guardadas."
        else:
            lineas = [f"{exp} = {res}  ({fecha[11:16]})" for exp, res, fecha in registros]
            texto_historial = "\n".join(lineas)

        if self.dialogo_historial:
            self.dialogo_historial.dismiss()

        self.dialogo_historial = MDDialog(
            title="Últimas operaciones",
            text=texto_historial,
            buttons=[
                MDFlatButton(
                    text="BORRAR",
                    on_release=self.borrar_historial,
                ),
                MDRaisedButton(
                    text="CERRAR",
                    on_release=lambda x: self.dialogo_historial.dismiss(),
                ),
            ],
        )
        self.dialogo_historial.open()

    def borrar_historial(self, *args):
        self.db.limpiar_historial()
        if self.dialogo_historial:
            self.dialogo_historial.dismiss()


if __name__ == "__main__":
    CalculadoraApp().run()
