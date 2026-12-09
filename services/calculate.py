import re
import sympy
from sympy import (sin, cos, tan, cot, sec, csc,
                   asin, acos, atan, acot, asec, acsc, pi, E)
from sympy.parsing.latex.lark import LarkLaTeXParser, TransformToSymPyExpr

DIRECTES = (sin, cos, tan, cot, sec, csc)
INVERSES = (asin, acos, atan, acot, asec, acsc)

# Le moteur lark de SymPy ne reconnaît pas \pi : on le remplace par une variable
# temporaire, puis on la change en vraie constante pi après la lecture.
PI_TEMP = r"P_{IVAL}"
NOM_PI_TEMP = "P_{IVAL}"


class Transformateur(TransformToSymPyExpr):
    """Garde les fonctions trigonométriques non calculées pendant la lecture,
    pour que la conversion en degrés puisse encore les trouver."""

    def _fn(nom_sympy):
        f = getattr(sympy, nom_sympy)
        return lambda self, tokens: f(tokens[1], evaluate=False)

    sin, cos, tan = _fn("sin"), _fn("cos"), _fn("tan")
    csc, sec, cot = _fn("csc"), _fn("sec"), _fn("cot")
    arcsin, arccos, arctan = _fn("asin"), _fn("acos"), _fn("atan")
    arccsc, arcsec, arccot = _fn("acsc"), _fn("asec"), _fn("acot")
    del _fn


_parseur = LarkLaTeXParser(transformer=Transformateur)


DEGRE = r"(\d+(?:\.\d+)?)\s*(?:\^\\circ|\^\{\\circ\}|°)"


def preparer(latex: str, degres: bool) -> str:
    latex = re.sub(r"\\pi(?![a-zA-Z])", lambda m: PI_TEMP, latex)
    if degres:
        # En mode degrés, 30° veut juste dire 30 : on enlève le symbole
        latex = re.sub(DEGRE, lambda m: m.group(1), latex)
    else:
        # En mode radians, 30° est converti en radians
        latex = re.sub(DEGRE,
                       lambda m: rf"({m.group(1)}\cdot\frac{{{PI_TEMP}}}{{180}})",
                       latex)
    return latex


def constantes(expr):
    remplacements = {}
    for s in expr.free_symbols:
        if s.name == NOM_PI_TEMP:
            remplacements[s] = pi
        elif s.name == "e":
            remplacements[s] = E
    return expr.xreplace(remplacements)


def en_degres(expr):
    expr = expr.replace(lambda e: isinstance(e, DIRECTES),
                        lambda e: e.func(e.args[0] * pi / 180, evaluate=False))
    expr = expr.replace(lambda e: isinstance(e, INVERSES),
                        lambda e: e * 180 / pi)
    return expr


def calculer(latex: str, degres: bool):
    expr = _parseur.doparse(preparer(latex, degres))
    if degres:
        expr = en_degres(expr)     # avant de remplacer pi, sinon sin(pi) devient 0 trop tôt
    expr = constantes(expr)
    exact = sympy.simplify(expr.doit())
    return exact, exact.evalf(15)