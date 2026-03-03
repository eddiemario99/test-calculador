import ast
import math
import operator as op
import tkinter as tk
from tkinter import messagebox


ALLOWED_BIN_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
}

ALLOWED_UNARY_OPS = {
    ast.UAdd: op.pos,
    ast.USub: op.neg,
}

ALLOWED_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "exp": math.exp,
    "abs": abs,
    "fact": math.factorial,
    "factorial": math.factorial,
}

ALLOWED_NAMES = {
    "pi": math.pi,
    "e": math.e,
}


def safe_eval(expr: str):
    """Evaluate math expressions using a restricted AST parser."""

    def _eval(node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Constante no permitida")

        if isinstance(node, ast.Name):
            if node.id in ALLOWED_NAMES:
                return ALLOWED_NAMES[node.id]
            raise ValueError(f"Nombre no permitido: {node.id}")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type in ALLOWED_BIN_OPS:
                return ALLOWED_BIN_OPS[op_type](_eval(node.left), _eval(node.right))
            raise ValueError("Operador no permitido")

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type in ALLOWED_UNARY_OPS:
                return ALLOWED_UNARY_OPS[op_type](_eval(node.operand))
            raise ValueError("Operador unario no permitido")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Llamada no permitida")
            fn_name = node.func.id
            if fn_name not in ALLOWED_FUNCTIONS:
                raise ValueError(f"Funcion no permitida: {fn_name}")
            args = [_eval(arg) for arg in node.args]
            return ALLOWED_FUNCTIONS[fn_name](*args)

        raise ValueError("Expresion no permitida")

    parsed = ast.parse(expr, mode="eval")
    return _eval(parsed.body)


class ScientificCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora Cientifica")
        self.geometry("440x590")
        self.resizable(False, False)
        self.configure(bg="#1f2933")

        self.expression = tk.StringVar()
        self._build_ui()

    def _build_ui(self):
        display = tk.Entry(
            self,
            textvariable=self.expression,
            font=("Consolas", 20),
            justify="right",
            bd=0,
            relief="flat",
            bg="#111827",
            fg="#f9fafb",
            insertbackground="#f9fafb",
        )
        display.grid(row=0, column=0, columnspan=6, padx=12, pady=(12, 6), ipadx=8, ipady=16, sticky="nsew")

        hint = tk.Label(
            self,
            text="Funciones: sin cos tan asin acos atan sqrt log ln exp fact | Constantes: pi e",
            bg="#1f2933",
            fg="#cbd5e1",
            font=("Segoe UI", 9),
        )
        hint.grid(row=1, column=0, columnspan=6, padx=12, pady=(0, 10), sticky="w")

        buttons = [
            ["C", "(", ")", "%", "^", "DEL"],
            ["sin", "cos", "tan", "log", "ln", "sqrt"],
            ["7", "8", "9", "/", "pi", "e"],
            ["4", "5", "6", "*", "asin", "acos"],
            ["1", "2", "3", "-", "atan", "exp"],
            ["0", ".", "fact", "+", "=", "ANS"],
        ]

        self.last_result = None

        for r, row in enumerate(buttons, start=2):
            for c, text in enumerate(row):
                btn = tk.Button(
                    self,
                    text=text,
                    font=("Segoe UI", 12, "bold"),
                    bg="#334155",
                    fg="#f8fafc",
                    activebackground="#475569",
                    activeforeground="#f8fafc",
                    bd=0,
                    relief="flat",
                    command=lambda t=text: self._on_button_click(t),
                    cursor="hand2",
                )
                btn.grid(row=r, column=c, padx=6, pady=6, sticky="nsew", ipadx=6, ipady=14)

        for col in range(6):
            self.grid_columnconfigure(col, weight=1)
        for row in range(8):
            self.grid_rowconfigure(row, weight=1)

        self.bind("<Return>", lambda _e: self._calculate())
        self.bind("<BackSpace>", lambda _e: self._delete_last())

    def _on_button_click(self, value: str):
        if value == "C":
            self.expression.set("")
            return
        if value == "DEL":
            self._delete_last()
            return
        if value == "=":
            self._calculate()
            return
        if value == "ANS":
            if self.last_result is not None:
                self.expression.set(self.expression.get() + str(self.last_result))
            return

        if value in {"sin", "cos", "tan", "asin", "acos", "atan", "log", "ln", "sqrt", "exp", "fact"}:
            self.expression.set(self.expression.get() + f"{value}(")
            return

        if value == "^":
            self.expression.set(self.expression.get() + "**")
            return

        self.expression.set(self.expression.get() + value)

    def _delete_last(self):
        expr = self.expression.get()
        self.expression.set(expr[:-1])

    def _calculate(self):
        expr = self.expression.get().strip()
        if not expr:
            return
        try:
            result = safe_eval(expr)
            self.last_result = result
            self.expression.set(str(result))
        except Exception as exc:
            messagebox.showerror("Error", f"Expresion invalida:\n{exc}")


if __name__ == "__main__":
    app = ScientificCalculator()
    app.mainloop()